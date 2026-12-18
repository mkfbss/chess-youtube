# Orbit moves for the second edit. Reuse the original geometry and lighting.
exec(open('set.py').read().split("if 'track'")[0])
sc.cycles.samples=3
sc.render.resolution_x=540
sc.render.resolution_y=960
sc.render.image_settings.quality=97
sc.cycles.max_bounces=2
for shot,count in [('crown',44),('tower',58),('offer',21),('prison',32),('final',26)]:
 for i in range(count):
  if os.path.isfile('out/motion/%s%03d.jpg'%(shot,i)):continue
  u=i/(count-1)
  a=u*u*(3-2*u)
  if shot=='crown':
   ang=-.75+1.48*a; r=1.65+1.95*u
   eye=(r*sin(ang),-r*cos(ang),1.84+.8*u);target=(0,0,1.52-.55*u);lens=37
  elif shot=='tower':
   ang=-.65+1.5*u;r=3.9-1.56*a
   eye=(-3+r*sin(ang),-r*cos(ang),3.6-2.78*a);target=(-3,0,.53+.22*u);lens=39
  elif shot=='offer':
   q.location=(-1,0,0)
   eye=(-2.66+2*u,-2.65,2.8-1.5*u);target=(-1,0,1.08);lens=34+6*u
  elif shot=='prison':
   q.location.z=-8;rook.location.x=-1
   eye=(-2.48+2.16*a,-2.1+.94*a,2.15+2.58*a);target=(-.5,-.4,.68);lens=37+5*u
  else:
   eye=(2.8-.84*u,-1.6+2.51*a,2.57-1.41*u);target=(0,0,1.08+.29*u);lens=36
  render('../out/motion/%s%03d'%(shot,i),eye,target,lens)
