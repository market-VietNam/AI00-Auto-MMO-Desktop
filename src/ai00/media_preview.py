from ai00.offline_pipeline import preview
from ai00.local_media import speech, render_fixture

def generate(db, principal, workspace, *, scenario, statement, identity, espeak, ffmpeg, fence=lambda: None, content_package=None, affiliate_policy=None, binding_revision=None):
    fence()
    result=preview(db,principal,workspace,scenario=scenario,statement=statement,identity=identity,local_synth=lambda text,settings:speech(text,settings,espeak=espeak,ffmpeg=ffmpeg,fence=fence),content_package=content_package,affiliate_policy=affiliate_policy,binding_revision=binding_revision)
    fence()
    result["video"]=render_fixture(result["audio"],identity["settings"]["sample_rate"],ffmpeg=ffmpeg,fence=fence)
    return result
