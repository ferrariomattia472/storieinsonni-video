sc=bpy.context.scene; sc.frame_start,sc.frame_end=1,N
if sys.argv[1]=="still": fr=[int(x) for x in sys.argv[2].split(",")]; d=f"{BASE}/hs"
else: fr=range(int(sys.argv[2]),min(N,int(sys.argv[3]))+1); d=f"{BASE}/hf"
os.makedirs(d,exist_ok=True)
for f in fr:
    p=f"{d}/f{f:04d}.png"
    if os.path.exists(p) and sys.argv[1]!="still": continue
    sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True)
