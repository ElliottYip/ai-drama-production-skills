import json,subprocess,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).parent
class T(unittest.TestCase):
 def fixture(self,p):
  b={'scene_block_id':'SCB-1','axis_of_action':'A-B','setups':[{'setup_id':'A','camera':{'camera_id':'C1','position':'south of table','height_m':1.45,'lens_mm':50,'look_direction':'north','axis_side':'south','shot_size':'medium','fov_cone_deg':42,'duty':'keep roles readable'},'actors':[{'actor_id':'owner','zone':'east owner side','frame_region':'right midground','body_orientation':'left','eyeline_target':'buyer','business_action':'controls vase','hand_occupancy':'both on vase'}],'background_anchors':['door'],'props':[],'end_state':'buyer stops'}]};p.write_text(json.dumps(b));return b
 def test_compile_validate(self):
  with tempfile.TemporaryDirectory() as d:
   d=Path(d);b=d/'b.json';self.fixture(b);c=d/'c.json'
   subprocess.run(['python3',str(ROOT/'compile_spatial_contract.py'),str(b),'--setup-id','A','--stage','first-frame','--output',str(c)],check=True)
   r=subprocess.run(['python3',str(ROOT/'validate_spatial_package.py'),str(b),str(c)]);self.assertEqual(r.returncode,0)
 def test_reject_geo_upload(self):
  with tempfile.TemporaryDirectory() as d:
   d=Path(d);b=d/'b.json';self.fixture(b);c=d/'c.json';subprocess.run(['python3',str(ROOT/'compile_spatial_contract.py'),str(b),'--setup-id','A','--stage','first-frame','--output',str(c)],check=True)
   r=d/'r.json';r.write_text(json.dumps({'input_assets':[{'asset_id':'GEO-START-1'}]}));x=subprocess.run(['python3',str(ROOT/'validate_spatial_package.py'),str(b),str(c),'--provider-receipt',str(r)]);self.assertNotEqual(x.returncode,0)
 def test_reject_unreferenced_critical_prop(self):
  with tempfile.TemporaryDirectory() as d:
   d=Path(d);b=d/'b.json';x=self.fixture(b);x['setups'][0]['props']=[{'prop_id':'P1','owner':'shop','position':'table','scale':'18cm','state':'old','narrative_critical':True,'first_required_segment':'A2','visible_before_required_action':False}];b.write_text(json.dumps(x));c=d/'c.json';subprocess.run(['python3',str(ROOT/'compile_spatial_contract.py'),str(b),'--setup-id','A','--stage','first-frame','--output',str(c)],check=True)
   r=subprocess.run(['python3',str(ROOT/'validate_spatial_package.py'),str(b),str(c)]);self.assertNotEqual(r.returncode,0)
if __name__=='__main__':unittest.main()
