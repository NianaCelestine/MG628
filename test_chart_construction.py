"""Headless Python/Plotly construction test using a Streamlit API shim.
This deliberately does not test Streamlit callbacks, DOM, or actual rendering.
"""
import sys, types, unittest, json, subprocess, os
from unittest.mock import patch
import app
class State(dict):
    __getattr__=dict.__getitem__
    __setattr__=dict.__setitem__
class Shim(types.ModuleType):
    def __init__(self,overrides):
        super().__init__('streamlit');self.overrides=overrides;self.session_state=State();self.figures=[]
    def __enter__(self): return self
    def __exit__(self,*args):return False
    def columns(self,sizes,**kwargs):return [self]*(sizes if isinstance(sizes,int) else len(sizes))
    def container(self,*args,**kwargs):return self
    expander=container
    popover=container
    def segmented_control(self,label,options,default=None,key=None,**kwargs):return self.overrides.get(key,default)
    def pills(self,label,options,default=None,key=None,**kwargs):return self.overrides.get(key,self.session_state.get(key,default))
    def selectbox(self,label,options,index=0,**kwargs):return options[index]
    def slider(self,label,*args,key=None,**kwargs):return self.session_state[key]
    def text_input(self,label,value='',**kwargs):return value
    def radio(self,label,options,index=0,**kwargs):return options[index]
    def plotly_chart(self,fig,**kwargs):fig.to_json(validate=True);self.figures.append(kwargs['key'])
    def __getattr__(self,name):return lambda *args,**kwargs:None
class ConstructionTests(unittest.TestCase):
    def test_workspaces(self):
        modes=[{'page':'Market intelligence'},{'page':'Market intelligence','profile_mode':'ML market profiles'}, {'page':'Digital commerce'},{'page':'Tourism & experiences'},{'page':'Tourism & experiences','trend_scale':'ML outlook','season_mode':'ML outlook'}, {'page':'Tourism & experiences','tour_segment':'Cruise','trend_scale':'2019 = 100','season_mode':'Observed seasonality'},{'page':'Competition'}, {'page':'Expansion planning'}, {'page':'Expansion planning','scenario':'Historical ranks'}, {'page':'Expansion planning','scenario':'Robustness'},{'page':'Data & governance'}]
        for opts in modes:
            with self.subTest(**opts):
                result=subprocess.run([sys.executable,__file__,'--single',json.dumps(opts)],capture_output=True,text=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1'})
                self.assertEqual(result.returncode,0,result.stderr[-3000:]);print(opts,result.stdout.strip())
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--single':
        st=Shim(json.loads(sys.argv[2]));sys.modules['streamlit']=st;app.main();print(st.figures)
    else: unittest.main()
