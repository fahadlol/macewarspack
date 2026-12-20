import json, zipfile
names = "dash_mace shock_mace swap_axe shieldbreaker_axe pierce_spear grapple_spear flame_sword rewind_wand pierce_shield".split()
with zipfile.ZipFile('macewars.zip') as z:
    root = 'assets/macewars/'
    def read(path):
        return json.loads(z.read(root+path+'.json'))
    assert z.read(root+'textures/item/forged.png')[:8] == b'\x89PNG\r\n\x1a\n'
    assert json.loads(z.read('pack.mcmeta'))['pack']['min_format'] == 75
    for name in names:
        key = 'macewars:item/'+name
        item = read('items/'+name)['model']
        base = read('models/item/'+name)
        if name.endswith('_spear'):
            assert item['property']=='minecraft:display_context'
            assert item['fallback']['model']==key+'_in_hand'
            assert read('models/item/'+name+'_in_hand')['parent']==key
            item=item['cases'][0]['model']
        if name=='pierce_shield':
            assert item['property']=='minecraft:using_item'
            raise_pose = item['on_true']
            assert raise_pose['property']=='minecraft:use_duration'
            assert raise_pose['entries'][-1]['model']['model']==key+'_blocking'
            assert [e['threshold'] for e in raise_pose['entries']]==[1,2,3]
            for node in [raise_pose['fallback']]+[e['model'] for e in raise_pose['entries']]:
                pose=read('models/item/'+node['model'].split('/')[-1])
                assert pose['parent']==key
                for hand in ['lefthand','righthand']:
                    assert 140 <= pose['display']['firstperson_'+hand]['rotation'][1] <= 220
            block=read('models/item/'+name+'_blocking')
            assert block['parent']==key and 'firstperson_lefthand' in block['display']
            item=item['on_false']
        assert item['model']==key
        assert base['textures']['metal']=='macewars:item/forged'
        assert len(base['elements'])>10 and 'gui' in base['display']
        for e in base['elements']:
            assert all(-16<=a<b<=32 for a,b in zip(e['from'],e['to']))
            assert len(e['faces'])==6
            for f in e['faces'].values():
                assert f['texture']=='#metal' and all(0<=v<=16 for v in f['uv'])
    print('Verified nine 3D weapon models and alternate poses')
