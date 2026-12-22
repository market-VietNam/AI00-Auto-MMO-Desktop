from ai00.offline_pipeline import preview
from ai00.local_media import speech, render_fixture

def generate(db, principal, workspace, *, scenario, statement, identity, espeak, ffmpeg, fence=lambda: None):
    result=preview(db,principal,workspace,scenario=scenario,statement=statement,identity=identity,local_synth=lambda text,settings:speech(text,settings,espeak=espeak,ffmpeg=ffmpeg,fence=fence))
    result["video"]=render_fixture(result["audio"],identity["settings"]["sample_rate"],ffmpeg=ffmpeg,fence=fence)
    return result
