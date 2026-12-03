"""Builds a Real-ESRGAN animevideov3 (SRVGGNetCompact x4) ONNX model from the
original weights, without PyTorch. Free AI upscaler for cartoon images."""
import numpy as np, onnx
from onnx import helper, TensorProto, numpy_helper

w = dict(np.load('/home/claude/cp/models/animevideov3.npz'))
nodes, inits = [], []

def init(name, arr):
    inits.append(numpy_helper.from_array(arr.astype(np.float32), name))

x = 'input'
idx = sorted({int(k.split('.')[1]) for k in w})
for i in idx:
    W = w.get(f'body.{i}.weight')
    if W.ndim == 4:  # conv
        init(f'w{i}', W); init(f'b{i}', w[f'body.{i}.bias'])
        out = f'c{i}'
        nodes.append(helper.make_node('Conv', [x, f'w{i}', f'b{i}'], [out], pads=[1, 1, 1, 1], kernel_shape=[3, 3]))
    else:  # PReLU per channel
        init(f'p{i}', W.reshape(-1, 1, 1))
        out = f'r{i}'
        nodes.append(helper.make_node('PRelu', [x, f'p{i}'], [out]))
    x = out
nodes.append(helper.make_node('DepthToSpace', [x], ['ps'], blocksize=4, mode='CRD'))
init('scales', np.array([1, 1, 4, 4], np.float32))
nodes.append(helper.make_node('Resize', ['input', '', 'scales'], ['up'], mode='nearest'))
nodes.append(helper.make_node('Add', ['ps', 'up'], ['output']))
g = helper.make_graph(nodes, 'srvgg',
                      [helper.make_tensor_value_info('input', TensorProto.FLOAT, [1, 3, None, None])],
                      [helper.make_tensor_value_info('output', TensorProto.FLOAT, [1, 3, None, None])], inits)
m = helper.make_model(g, opset_imports=[helper.make_opsetid('', 13)])
m.ir_version = 8
onnx.checker.check_model(m)
onnx.save(m, '/home/claude/cp/models/realesr_animevideov3_x4.onnx')
print('saved')
