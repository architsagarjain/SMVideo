"""Photo enhancement with realesr-general-x4v3 (BSD-3, xinntao/Real-ESRGAN) run through onnxruntime.
sr.py model  -> .work/sr/m.onnx     |     import: up(img_bgr_uint8) -> 4x float image. Weights are read with a restricted unpickler."""
import sys,os,zipfile,pickle,collections,numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=ROOT+'/.work/sr/'
def weights():
    z=zipfile.ZipFile(D+'realesr-general-x4v3.pth'); r=[n for n in z.namelist() if n.endswith('data.pkl')][0][:-8]
    class U(pickle.Unpickler):
        def find_class(s,m,n):
            if (m,n)==('collections','OrderedDict'): return collections.OrderedDict
            if n=='_rebuild_tensor_v2': return lambda st,off,size,stride,*a: st[off:off+int(np.prod(size))].reshape(size)
            if (m,n)==('torch','FloatStorage'): return 'f'
            raise pickle.UnpicklingError(f'{m}.{n}')
        def persistent_load(s,p): return np.frombuffer(z.read(r+'data/'+p[2]),np.float32)
    d=U(z.open(r+'data.pkl')).load(); return d.get('params_ema') or d.get('params') or d
def model():
    sys.path.insert(0,D+'pylib'); import onnx; from onnx import helper as h,numpy_helper as nh,TensorProto as T
    w=weights(); N,I=[],[]; x='x'; idx=sorted({int(k.split('.')[1]) for k in w})
    for i in idx:
        k=w[f'body.{i}.weight']; o=f'y{i}'
        if k.ndim==4: I+=[nh.from_array(k.copy(),f'w{i}'),nh.from_array(w[f'body.{i}.bias'].copy(),f'b{i}')]; N.append(h.make_node('Conv',[x,f'w{i}',f'b{i}'],[o],kernel_shape=[3,3],pads=[1]*4))
        else: I.append(nh.from_array(k.reshape(-1,1,1).copy(),f'w{i}')); N.append(h.make_node('PRelu',[x,f'w{i}'],[o]))
        x=o
    I.append(nh.from_array(np.float32([1,1,4,4]),'sc')); N+=[h.make_node('DepthToSpace',[x],['ps'],blocksize=4,mode='CRD'),h.make_node('Resize',['x','','sc'],['nn'],mode='nearest',coordinate_transformation_mode='asymmetric',nearest_mode='floor'),h.make_node('Add',['ps','nn'],['out'])]
    g=h.make_graph(N,'g',[h.make_tensor_value_info('x',T.FLOAT,[1,3,'h','w'])],[h.make_tensor_value_info('out',T.FLOAT,[1,3,'H','W'])],I); m=h.make_model(g,opset_imports=[h.make_opsetid('',16)]); m.ir_version=8; onnx.checker.check_model(m); onnx.save(m,D+'m.onnx'); print('layers',len(idx))
_s=None
def up(a,tile=320,pad=12,th=2):
    global _s; import onnxruntime as ort
    if _s is None: q=ort.SessionOptions(); q.intra_op_num_threads=th; _s=ort.InferenceSession(D+'m.onnx',q,providers=['CPUExecutionProvider'])
    H,W=a.shape[:2]; o=np.zeros((H*4,W*4,3),np.float32); p=np.pad(a,((pad,pad),(pad,pad),(0,0)),'reflect')
    for y in range(0,H,tile):
        for x in range(0,W,tile):
            t=p[y:y+tile+2*pad,x:x+tile+2*pad][...,::-1].astype(np.float32)/255; r=_s.run(None,{'x':t.transpose(2,0,1)[None].copy()})[0][0].transpose(1,2,0)[pad*4:-pad*4,pad*4:-pad*4,::-1]; o[y*4:y*4+r.shape[0],x*4:x*4+r.shape[1]]=r[:H*4-y*4,:W*4-x*4]
    return np.clip(o,0,1)*255
if __name__=='__main__': model()
