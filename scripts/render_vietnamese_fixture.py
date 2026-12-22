import subprocess as s, pathlib, json, time, tempfile
from PIL import Image, ImageDraw
sentences=['Đây là video kiểm thử kỹ thuật, không phải quảng cáo sản phẩm.','Hệ thống thử nghiệm tạo hình ảnh, giọng đọc tiếng Việt và phụ đề trên máy tính.','Mọi dữ liệu trong video chỉ là minh họa.','Trước khi đăng nội dung thật, cần kiểm tra quyền sử dụng hình ảnh, thông tin sản phẩm và chính sách nền tảng.','Không tự động đăng tải khi chưa được cấp quyền.','Mục tiêu là giảm chi phí sản xuất và đo lường hiệu quả thực tế.']
def stamp(t):
    m=round(t*1000)
    return f'{m//3600000:02}:{m//60000%60:02}:{m//1000%60:02},{m%1000:03}'
def render(p):
    start=time.monotonic()
    offset=0
    subs=[]
    files=[]
    for i,txt in enumerate(sentences):
        name=f'voice{i}.wav'
        s.run(['espeak','-v','vi','-s','100','-w',name,txt],cwd=p,check=True,timeout=15)
        dur=float(s.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',name],cwd=p,timeout=10))
        subs.append(f'{i+1}\n{stamp(offset)} --> {stamp(offset+dur)}\n{txt}\n')
        offset+=dur
        files.append(f"file '{name}'")
    (p/'captions.srt').write_text('\n'.join(subs),encoding='utf-8')
    (p/'audio.txt').write_text('\n'.join(files)+'\n',encoding='utf-8')
    im=Image.new('RGB',(540,960),'#172c42')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((110,220,430,650),radius=32,fill='#dbe7ef')
    d.rectangle((180,300,360,550),fill='#567d98')
    d.ellipse((230,570,310,650),fill='#b8cbd7')
    im.save(p/'fixture.png')
    if not 30<=offset<=60:
        raise ValueError("duration outside fixture target")
    s.run(['ffmpeg','-nostdin','-v','error','-loop','1','-framerate','24','-i','fixture.png','-f','concat','-safe','1','-i','audio.txt','-vf',"subtitles=captions.srt:force_style='FontName=DejaVu Sans,FontSize=12,MarginV=35'",'-c:v','libx264','-threads','2','-preset','ultrafast','-pix_fmt','yuv420p','-c:a','aac','-shortest','-movflags','+faststart','demo.mp4'],cwd=p,check=True,timeout=90)
    s.run(['ffmpeg','-v','error','-i','demo.mp4','-f','null','-'],cwd=p,check=True,timeout=30)
    print(json.dumps({'elapsed':time.monotonic()-start,'speech_seconds':offset}))
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        render(pathlib.Path(d))
