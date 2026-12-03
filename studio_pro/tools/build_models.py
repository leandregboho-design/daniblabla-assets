"""Convertit les poids Real-ESRGAN (.pth) en modeles ONNX, sans PyTorch.
Modeles : realesr-general-x4v3 (photo realiste) et sa version anti-bruit (wdn),
melanges selon la force de debruitage voulue. A lancer une seule fois.
"""
import os, sys, pickle, zipfile, numpy as np, onnx
from onnx import helper, TensorProto, numpy_helper

HERE = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(HERE, '..', 'models')


class _Stor:
    def __init__(self, key, dtype): self.key, self.dtype = key, dtype


def load_pth(path):
    """Lit un fichier torch (format zip) et rend un dict nom -> numpy."""
    z = zipfile.ZipFile(path)
    root = z.namelist()[0].split('/')[0]
    DT = {'FloatStorage': np.float32, 'HalfStorage': np.float16, 'LongStorage': np.int64, 'IntStorage': np.int32}

    def rebuild(storage, offset, size, stride, *a):
        raw = np.frombuffer(z.read(f'{root}/data/{storage.key}'), dtype=storage.dtype)
        n = int(np.prod(size)) if len(size) else 1
        if not len(size):
            return raw[offset:offset + 1].copy().reshape(())
        st = [s * raw.itemsize for s in stride]
        return np.lib.stride_tricks.as_strided(raw[offset:], shape=tuple(size), strides=st).copy()

    class U(pickle.Unpickler):
        def find_class(self, mod, name):
            if name == '_rebuild_tensor_v2': return rebuild
            if name == 'OrderedDict':
                import collections; return collections.OrderedDict
            if name.endswith('Storage'): return name
            return super().find_class(mod, name)

        def persistent_load(self, pid):
            _, typ, key, loc, numel = pid
            return _Stor(key, DT.get(typ if isinstance(typ, str) else typ.__name__, np.float32))

    d = U(z.open(f'{root}/data.pkl')).load()
    for k in ('params_ema', 'params', 'state_dict'):
        if isinstance(d, dict) and k in d: d = d[k]; break
    return {k: np.asarray(v, np.float32) for k, v in d.items()}


def srvgg_onnx(w, out):
    nodes, inits = [], []
    def init(n, a): inits.append(numpy_helper.from_array(np.asarray(a, np.float32), n))
    x = 'input'
    for i in sorted({int(k.split('.')[1]) for k in w}):
        W = w[f'body.{i}.weight']
        if W.ndim == 4:
            init(f'w{i}', W); init(f'b{i}', w[f'body.{i}.bias']); o = f'c{i}'
            nodes.append(helper.make_node('Conv', [x, f'w{i}', f'b{i}'], [o], pads=[1, 1, 1, 1], kernel_shape=[3, 3]))
        else:
            init(f'p{i}', W.reshape(-1, 1, 1)); o = f'r{i}'
            nodes.append(helper.make_node('PRelu', [x, f'p{i}'], [o]))
        x = o
    nodes.append(helper.make_node('DepthToSpace', [x], ['ps'], blocksize=4, mode='CRD'))
    init('scales', np.array([1, 1, 4, 4]))
    nodes.append(helper.make_node('Resize', ['input', '', 'scales'], ['up'], mode='nearest'))
    nodes.append(helper.make_node('Add', ['ps', 'up'], ['output']))
    g = helper.make_graph(nodes, 'srvgg', [helper.make_tensor_value_info('input', TensorProto.FLOAT, [1, 3, None, None])],
                          [helper.make_tensor_value_info('output', TensorProto.FLOAT, [1, 3, None, None])], inits)
    m = helper.make_model(g, opset_imports=[helper.make_opsetid('', 13)]); m.ir_version = 8
    onnx.checker.check_model(m); onnx.save(m, out)


if __name__ == '__main__':
    a = load_pth(os.path.join(M, 'general_x4v3.pth'))
    b = load_pth(os.path.join(M, 'general_wdn_x4v3.pth'))
    # deux versions : detail maximum, et equilibre (50 % anti-bruit), comme l'option -dn de Real-ESRGAN
    srvgg_onnx(a, os.path.join(M, 'photo_x4_detail.onnx'))
    srvgg_onnx({k: 0.5 * a[k] + 0.5 * b[k] for k in a}, os.path.join(M, 'photo_x4_doux.onnx'))
    print('ok', len(a), 'tenseurs')
