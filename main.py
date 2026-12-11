from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle, Line, Ellipse, Triangle
from kivy.core.window import Window
from kivy.metrics import dp
from random import randint, choice
from math import sin, cos, pi

# Paper-style territory game. The arena is drawn with a tilted grid to give
# a simple 3D/isometric look while keeping controls smooth on Android.

class Arena(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.cols, self.rows = 18, 18
        self.owner = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.player = [9, 9]
        self.direction = [1, 0]
        self.trail = []
        self.outside = False
        self.score = 0
        self.lives = 3
        self.game_over = False
        self.enemy = [3, 4]
        self.enemy_dir = [1, 0]
        self.enemy_trail = []
        self.owner[9][9] = 1
        self.owner[9][10] = 1
        self.owner[10][9] = 1
        self.owner[10][10] = 1
        self.bind(size=self.redraw, pos=self.redraw)
        Clock.schedule_interval(self.step, .17)

    def cell_size(self):
        return min(self.width/(self.cols+2), self.height/(self.rows+3))

    def xy(self, x, y):
        s=self.cell_size()
        ox=self.x+(self.width-self.cols*s)/2
        oy=self.y+(self.height-self.rows*s)/2
        # slight perspective shear for an isometric-board feel
        return ox+x*s + (y-self.rows/2)*s*.10, oy+y*s

    def redraw(self, *args):
        self.canvas.clear()
        with self.canvas:
            Color(.035,.07,.13,1); Rectangle(pos=self.pos,size=self.size)
            s=self.cell_size()
            # board shadow and tiles
            ox=self.x+(self.width-self.cols*s)/2
            oy=self.y+(self.height-self.rows*s)/2
            Color(.10,.18,.27,1)
            Rectangle(pos=(ox-3,oy-3),size=(self.cols*s+6,self.rows*s+6))
            for y in range(self.rows):
                for x in range(self.cols):
                    px,py=self.xy(x,y)
                    if self.owner[y][x]==1: Color(.05,.72,.95,1)
                    elif self.owner[y][x]==2: Color(.96,.30,.27,1)
                    else: Color(.13,.22,.31,1)
                    Rectangle(pos=(px,py),size=(s*.94,s*.94))
                    Color(.22,.34,.43,.55)
                    Line(rectangle=(px,py,s*.94,s*.94),width=.5)
            # player trail
            Color(1,.91,.25,1)
            for x,y in self.trail:
                px,py=self.xy(x,y); Rectangle(pos=(px,py),size=(s*.94,s*.94))
            # enemy marker
            ex,ey=self.xy(*self.enemy)
            Color(1,.25,.22,1); Ellipse(pos=(ex+s*.12,ey+s*.12),size=(s*.7,s*.7))
            # player marker
            px,py=self.xy(*self.player)
            Color(.95,1,1,1); Ellipse(pos=(px+s*.10,py+s*.10),size=(s*.75,s*.75))
            Color(.02,.25,.42,1); Ellipse(pos=(px+s*.31,py+s*.31),size=(s*.33,s*.33))

    def change_dir(self, dx, dy):
        if self.game_over: return
        if [dx,dy] != [-self.direction[0],-self.direction[1]]:
            self.direction=[dx,dy]

    def step(self, dt):
        if self.game_over: return
        nx=self.player[0]+self.direction[0]
        ny=self.player[1]+self.direction[1]
        if nx<0 or ny<0 or nx>=self.cols or ny>=self.rows:
            self.hit(); return
        self.player=[nx,ny]
        if self.owner[ny][nx] != 1:
            self.trail.append((nx,ny))
        else:
            if self.trail:
                for tx,ty in self.trail: self.owner[ty][tx]=1
                self.score += len(self.trail)*5
                self.trail=[]
        # enemy moves occasionally and changes direction at edges
        if randint(0,2)==0:
            if randint(0,4)==0:
                self.enemy_dir=choice([(1,0),(-1,0),(0,1),(0,-1)])
            ex=self.enemy[0]+self.enemy_dir[0]; ey=self.enemy[1]+self.enemy_dir[1]
            if ex<0 or ey<0 or ex>=self.cols or ey>=self.rows:
                self.enemy_dir=(-self.enemy_dir[0],-self.enemy_dir[1])
            else: self.enemy=[ex,ey]
        # trail touched by enemy or enemy touches player
        if self.player==self.enemy or self.enemy in self.trail:
            self.hit()
        self.redraw()

    def hit(self):
        self.trail=[]
        self.lives-=1
        self.player=[9,9]
        self.direction=[1,0]
        if self.lives<=0: self.game_over=True
        self.redraw()

    def reset(self):
        self.__init__()
        self.game_over=False

class PaperGame(App):
    def build(self):
        Window.clearcolor=(.03,.06,.1,1)
        root=FloatLayout()
        self.arena=Arena(size_hint=(1,.80),pos_hint={'x':0,'y':.16})
        root.add_widget(self.arena)
        self.hud=Label(text='PAPER 3D   |   Ball: 0   Jon: 3',size_hint=(1,.08),
                       pos_hint={'x':0,'y':.91},font_size='18sp',bold=True)
        root.add_widget(self.hud)
        controls=FloatLayout(size_hint=(1,.23),pos_hint={'x':0,'y':0})
        def key(text,x,y,dx,dy):
            b=Button(text=text,size_hint=(.19,.42),pos_hint={'x':x,'y':y},
                     font_size='22sp',background_color=(.08,.45,.72,1))
            b.bind(on_press=lambda *_: self.arena.change_dir(dx,dy))
            controls.add_widget(b)
        key('▲',.405,.53,0,1); key('▼',.405,.02,0,-1)
        key('◀',.20,.27,-1,0); key('▶',.61,.27,1,0)
        root.add_widget(controls)
        Clock.schedule_interval(self.update_hud,.15)
        return root

    def update_hud(self,dt):
        a=self.arena
        if a.game_over:
            self.hud.text=f'O‘YIN TUGADI!   Ball: {a.score}   |   Qayta boshlash uchun ▶ ni bosing'
            # tap right button to restart
            a.game_over=False
            a.lives=3
        else:
            self.hud.text=f'PAPER 3D   |   Ball: {a.score}   |   Jon: {a.lives}'

if __name__ == '__main__':
    PaperGame().run()
