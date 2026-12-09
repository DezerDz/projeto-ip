"""Percorre a mesma fase jogável usando apenas comandos de movimento e interação."""
import os
os.environ["SDL_VIDEODRIVER"]="dummy"
os.environ["SDL_AUDIODRIVER"]="dummy"
from pathlib import Path
import subprocess
import pygame
pygame.init()
from fase3_jogavel import Fase3, WIDTH, HEIGHT, DT

tela=pygame.display.set_mode((WIDTH,HEIGHT))
f=Fase3(("condicionais","loops"))
out=Path(__file__).parent/"fase3-jogavel-v3.mp4"
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo",
    "-pixel_format","rgb24","-video_size",f"{WIDTH}x{HEIGHT}","-framerate","30",
    "-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",str(out)],stdin=subprocess.PIPE)
stage=0
hold=0
frame=0
while frame<2600 and hold<180:
    keys=[]
    right=False
    x=f.aluno.x
    if stage==0:
        right=x<395
        if not right:stage=1
    elif stage==1:
        keys=[pygame.K_e];stage=2
    elif stage==2:
        if not f.plataforma.moving:stage=3
    elif stage==3:
        right=x<530
        if not right:stage=4
    elif stage==4:
        keys=[pygame.K_e];stage=5
    elif stage==5:
        if not f.plataforma.moving:stage=6
    elif stage==6:
        right=x<1500
        if not right:stage=7
    elif stage==7:
        keys=[pygame.K_e];stage=8
    elif stage==8:
        if not f.elevador.moving:stage=9
    elif stage==9:
        right=x<1740
        if not right:stage=10
    elif stage==10:
        keys=[pygame.K_e];stage=11
    elif stage==11:
        if f.wall.bottom<0:stage=12
    elif stage==12:
        right=True
        if f.estado=="arena":stage=13
    elif stage==13:
        hold+=1
    f.update(DT,keys,direita=right)
    f.draw(tela)
    if stage==13 and hold==30:
        pygame.image.save(tela,str(out.with_suffix(".png")))
    if frame%2==0:
        p.stdin.write(pygame.image.tobytes(tela,"RGB"))
    frame+=1
p.stdin.close()
assert p.wait()==0
assert f.estado=="arena" and len(f.anotacoes)==3,(stage,f.aluno.x,f.aluno.y,f.log)
print("OK: percurso real completo, sem teletransporte:",f.log)
pygame.quit()
