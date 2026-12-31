"""Export the approved 034 cels losslessly. Coordinates refer to the action band y=500:1500."""
from pathlib import Path
import hashlib, json
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
STILLS = sorted((ROOT/'stills').glob('*.png'))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def polygon(*xy):
    canvas = Image.new('1',(1000,1000))
    ImageDraw.Draw(canvas).polygon(list(xy),fill=1)
    return np.asarray(canvas)

def rect(a,b,c,d):
    return polygon(a,b,c,b,c,d,a,d)

def split(n,src):
    pix=np.asarray(src)[500:1500,:1000].astype('int16')
    r,g,b = pix.transpose(2,0,1)
    # Keep irregular bristles and anti-aliased pigment. Fill only enclosed areas.
    ink=(g<191)|(r<174)
    hard=(g<128)&(r<160)
    def silhouette(m):
        near=nd.binary_dilation(m,iterations=2)
        filled=nd.binary_fill_holes(nd.binary_closing(m,iterations=2))
        return filled | (near & ((g<225)|(r<216))) | m
    matte=silhouette(ink)
    if n==3:
        matte=silhouette(hard)
        matte |= (ink & rect(0,815,990,990))
        matte |= (ink & rect(745,406,965,643))
    lab=np.zeros(matte.shape,dtype=np.uint8)
    names=[]
    def take(name,mask,base=None):
        valid=matte if base is None else base
        names.append(name)
        lab[mask & valid]=len(names)
    def feature(name,xy,kind='ink'):
        window=rect(*xy)
        if kind=='red':
            m=nd.binary_dilation((r-g>21)&window,iterations=1)
        elif kind=='gold':
            m=nd.binary_dilation(((r-g>34)|(g-b>116))&window,iterations=1)
        else:
            m=nd.binary_dilation(hard & window,iterations=2)
        take(name,window,nd.binary_fill_holes(m))
    def eyes(prefix,left,right,mouth):
        feature(prefix+'eye_L',left)
        feature(prefix+'eye_R',right)
        feature(prefix+'mouth',mouth)
    if n==1:
        take('desk',rect(0,681,830,900))
        take('ttakji',polygon(155,90,658,95,657,400,568,511,596,610,618,695,598,701,558,683,526,716,488,695,451,718,415,695,375,718,342,696,295,718,260,692,202,714,190,648))
        take('ttakji_arm_L',polygon(42,467,158,458,169,538,205,548,217,550,214,574,222,615,207,637,110,629,44,554))
        take('coin',polygon(85,437,138,423,187,434,191,514,150,524,143,492,127,484,99,489,84,473))
        take('tremble',polygon(30,391,206,381,229,449,202,467,164,430,134,425,102,432,67,468))
        take('surprise',polygon(115,123,287,123,287,196,197,243,115,249))
        take('pencil',polygon(569,523,627,442,685,420,669,499,617,551,596,530))
        take('ttakji_hand_R',polygon(515,532,558,522,598,523,625,542,644,601,603,620,582,618,544,618,515,592))
        take('swipe',rect(637,549,829,653))
        take('card',polygon(670,423,740,398,896,343,962,481,944,519,838,531,741,569,715,562))
        take('spark_small',rect(675,330,738,404))
        take('spark_big',rect(729,263,811,360))
        feature('sweat_1',(509,309,554,383))
        feature('sweat_2',(524,383,572,444))
        feature('brows',(310,363,500,431))
        eyes('ttakji_', (331,432,368,490),(429,434,471,491),(335,498,448,550))
        feature('cheek_L',(240,461,324,534),'red')
        feature('cheek_R',(462,465,546,533),'red')
    elif n==2:
        # Treat the printed divider as ink only. No rectangular crop around either figure.
        matte &= rect(0,0,963,960)
        take('waekong',rect(0,0,469,900))
        take('deopseok',rect(478,0,970,900))
        take('divider',rect(469,178,481,555))
        take('divider_low',rect(468,612,482,842))
        take('waekong_exclaim',rect(349,182,443,275))
        take('deopseok_exclaim',polygon(608,155,768,155,768,211,707,251,608,258))
        for j,box in enumerate([(797,185,879,293),(852,278,922,365),(905,365,961,442)]):
            take('spark_'+str(j+1),rect(*box))
        eyes('waekong_',(208,411,243,453),(317,351,350,388),(261,399,351,504))
        feature('waekong_brow',(259,283,317,333))
        feature('waekong_cheek_L',(132,460,240,547),'red')
        feature('waekong_cheek_R',(356,353,433,432),'red')
        eyes('deopseok_',(590,345,688,461),(723,329,821,422),(685,417,764,530))
        take('tail',polygon(461,555,530,543,561,580,561,617,545,645,523,709,493,703,484,639,456,610))
        take('lunch',polygon(128,690,140,636,158,612,186,602,237,601,263,597,300,588,337,582,381,600,405,650,405,739,372,766,341,775,205,777,146,766))
        take('waekong_arm_L',polygon(53,634,141,658,137,673,166,680,183,706,185,732,173,755,151,771,110,771,49,754))
        take('waekong_arm_R',polygon(397,640,441,615,466,662,467,757,409,759,387,749,374,730,375,699,384,676,400,667))
        take('plate',polygon(537,651,555,623,615,598,690,591,737,585,744,598,789,607,817,630,829,665,810,713,749,739,635,747,570,724))
        take('perfume',polygon(799,605,808,515,838,488,846,435,857,433,881,441,917,435,944,457,929,500,908,508,956,514,956,605,910,638,823,633))
        take('deopseok_arm_R',polygon(824,666,839,637,864,628,876,607,899,597,924,594,960,610,965,676,864,718,833,712))
        take('deopseok_hand_L',polygon(502,720,522,687,543,675,568,672,594,684,611,707,614,732,602,763,576,777,510,777))
    elif n==3:
        take('waekong',rect(0,0,634,824))
        take('desk',rect(0,816,999,999))
        take('focus',rect(493,100,603,203))
        eyes('waekong_',(279,315,318,365),(392,277,430,315),(355,322,418,398))
        feature('brow_L',(226,279,312,320))
        feature('brow_R',(368,216,433,280))
        feature('cheek_L',(177,362,300,458),'red')
        feature('cheek_R',(434,266,537,352),'red')
        take('receipt',polygon(416,533,440,453,466,394,512,401,574,457,543,547,541,632,506,639,418,638))
        take('waekong_hand_R',polygon(502,405,514,375,537,354,568,344,627,360,636,459,570,461,541,455,512,437))
        take('scissors',polygon(268,544,279,507,302,484,338,476,371,492,386,532,481,497,508,511,502,524,416,574,401,582,394,624,374,652,324,668,296,657))
        take('waekong_arm_L',polygon(105,640,128,594,168,572,218,575,248,553,276,539,304,539,332,550,350,581,350,613,330,647,296,659,272,655,238,687,196,703,149,694,121,673))
        take('gift',polygon(489,702,556,651,591,623,632,646,917,644,960,683,904,761,899,875,861,917,540,915,532,771))
        take('coin_trail',polygon(553,499,640,499,692,565,675,586,551,539))
        take('coin_1',polygon(575,527,606,494,663,508,665,554,650,579,601,576,576,557))
        take('coin_2',polygon(649,595,687,566,726,580,738,620,711,649,679,647,653,629))
        take('coin_3',polygon(706,656,721,632,748,621,774,633,777,673,762,702,726,706,704,692))
        for j,box in enumerate([(681,455,750,548),(696,319,777,417),(799,544,878,639)]):
            take('spark_'+str(j+1),rect(*box))
        take("rays",polygon(757,408,940,408,940,616,877,614,862,543,757,523))
        for j,box in enumerate([(201,841,318,912),(325,851,412,916),(402,830,513,892)]):
            feature('snip_'+str(j+1),box)
    else:
        take('desk',rect(0,660,999,928))
        take('deopseok',rect(480,110,998,667))
        take('tail',polygon(853,530,877,473,942,452,983,493,968,671,853,668,872,612))
        take('waekong',polygon(38,76,484,76,487,303,509,346,496,430,492,465,460,502,531,643,481,672,71,667))
        eyes('waekong_',(210,365,304,431),(346,309,447,367),(303,388,391,446))
        feature('waekong_brow',(298,235,358,292))
        eyes('deopseok_',(572,344,662,411),(720,293,820,353),(664,365,764,431))
        take('waekong_arm_L',polygon(124,663,186,583,197,574,187,541,209,503,244,496,286,518,302,562,267,648,193,697,151,694))
        take('waekong_arm_R',polygon(367,531,391,492,421,464,452,460,479,485,475,518,459,546,510,612,489,676,407,658,385,613))
        take('deopseok_paw_L',polygon(544,631,568,604,638,588,671,597,695,632,682,700,558,697))
        take('deopseok_paw_R',polygon(717,635,730,606,759,587,827,591,868,621,872,694,728,701))
        take('lunch',polygon(166,731,187,678,218,654,264,645,356,641,423,645,458,652,479,677,497,782,465,842,182,842,166,790))
        take('pad',polygon(574,765,604,713,619,708,742,708,763,716,778,750,774,797,750,815,584,811))
    return names,lab

def refine(i,src,names,lab):
    rgb=np.array(src)[500:1500,:1000]
    r,g,b=rgb.transpose(2,0,1).astype('int16')
    # Resolve ambiguous interior pixels at shared ink strokes by enclosed region.
    bright=(g>103)|(r>145)
    # Avoid leaking open silhouettes to the outside.
    cc,count=nd.label(bright & (lab>0))
    idx={s:j for j,s in enumerate(names,1)}
    structural={'waekong','deopseok','ttakji','coin','desk','scissors','gift','lunch','tail','pad','perfume','plate','pencil','receipt','coin_1','coin_2','coin_3'}
    structural.update(s for s in names if any(t in s for t in ('arm','hand','paw')))
    st=np.isin(lab,[idx[s] for s in structural if s in idx])
    for k,sl in enumerate(nd.find_objects(cc),1):
        m=(cc[sl]==k)&st[sl]
        if m.sum()<12:continue
        c=np.bincount(lab[sl][m])
        if c.max()>m.sum()*.54 and np.count_nonzero(c)>1:
            lab[sl][m]=c.argmax()
    # Place the cut in the dark stroke instead of splitting the watercolor wash.
    safe = bright & st
    pos=nd.distance_transform_edt(~safe,return_distances=False,return_indices=True)
    new=lab[tuple(pos)]
    edge=(~bright)&st
    lab[edge]=new[edge]
    return cleanup(i,lab,idx)

def plan(i):
    p=STILLS[i-1]
    src=Image.open(p).convert('RGB')
    assert src.size==(1080,1920)
    names,lab=split(i,src)
    return src,names,refine(i,src,names,lab)

def cleanup(i,lab,idx):
    def keep(name,target):
        c,_=nd.label(lab==idx[name],np.ones((3,3)))
        k=np.bincount(c.ravel())[1:].argmax()+1
        lab[(c!=0)&(c!=k)]=idx.get(target,0)
    if i==1:
        keep('spark_small','card')
        keep('spark_big','spark_small')
    if i==2:
        for name in ['spark_2','deopseok_eye_R','deopseok_mouth']:
            keep(name,'deopseok')
        keep('waekong_mouth','waekong')
        keep('tail','divider_low')
        lab[(lab==idx['divider_low'])&rect(456,511,488,565)]=idx['divider']
        lab[(lab==idx['deopseok'])&rect(464,614,484,832)]=idx['divider_low']
    if i==3:
        keep('snip_3','snip_2')
        lab[(lab==idx['coin_trail'])&rect(510,460,554,524)]=idx['receipt']
        lab[(lab==idx['waekong'])&rect(465,800,620,851)]=idx['desk']
        lab[(lab==idx['waekong'])&rect(520,472,590,557)]=idx['receipt']
        lab[(lab==idx['waekong_hand_R'])&polygon(507,315,600,317,600,360,550,358,515,372)]=idx['waekong']
        lab[(lab==idx['waekong'])&rect(547,470,601,550)]=idx['coin_trail']
        lab[(lab==idx['waekong'])&rect(549,580,637,700)]=idx['gift']
    if i==4:
        lab[polygon(465,480,484,466,498,494,528,535,567,550,541,611,543,658,507,659,516,582)&(lab!=0) & np.isin(lab,[idx['waekong'],idx['deopseok']])]=0
        lab[(lab==idx['tail'])&rect(892,662,934,691)]=idx['desk']
    if i==4:
        # Include contact contours wherever the pad rests on wood.
        for name,area in [("pad",rect(560,700,802,823)),("lunch",rect(155,691,493,850))]:
            obj=lab==idx[name]
            lab[area&nd.binary_dilation(obj,iterations=7)&(lab==idx["desk"])]=idx[name]
    if i==2:
        lab[rect(525,780,872,832)&(lab==0)&polygon(542,784,853,777,866,816,782,819,683,820,547,815)]=idx["deopseok"]
    if i==3:
        lab[(lab==0)&nd.binary_dilation(lab==idx["rays"],iterations=3)]=idx["rays"]
    return lab

def export(i):
    src,names,lab=plan(i)
    out=ROOT/'layers'/STILLS[i-1].stem
    out.mkdir(parents=True,exist_ok=True)
    rgb=np.array(src)
    patch=rgb[500:1500,:1000]
    bg=rgb.copy()
    base=bg[500:1500,:1000]
    # Fill the unseen paper with samples from the upper margin, never a cutout of the frame.
    y,x=np.indices(lab.shape)
    fg=lab>0
    base[fg]=rgb[y[fg]%400+35,x[fg]]
    if i==3:
        spot=((x-407)**2+(y-416)**2<394**2)&fg
        base[spot]=patch[98+y[spot]%43,467+x[spot]%28]
        # Sample only nearby uncovered paper for effects over the spotlight fade.
        transient=np.isin(lab,[j for j,s in enumerate(names,1) if s.startswith(("coin","spark","rays","focus"))])
        near=nd.distance_transform_edt(nd.binary_dilation(fg,iterations=3),return_distances=False,return_indices=True)
        base[transient]=patch[tuple(near[:,transient])]
    if i==2:
        edge=rect(964,365,981,693)&~fg
        base[edge]=rgb[y[edge]%345,x[edge]]
        names.append("paper_edge")
        lab[edge]=len(names)
    idx={name:j for j,name in enumerate(names,1)}
    layers=[]
    def save(name,rgba,offset):
        path=out/(name+'.png')
        rgba.save(path,compress_level=4)
        layers.append(dict(name=name,file=path.relative_to(ROOT).as_posix(),xy=list(map(int,offset)),size=list(rgba.size),sha256=sha(path)))
    save('background',Image.fromarray(bg),(0,0))
    order=['desk','divider','divider_low','tail','ttakji','waekong','deopseok','gift','receipt','lunch','plate','perfume','scissors','coin','pencil']
    order=[s for s in order if s in idx]+[s for s in names if s not in order]
    for name in order:
        mask=lab==idx[name]
        hidden=np.zeros_like(mask)
        # Supply concealed fill under the face and detachable props. Never alter visible ink.
        texture=None
        if name in ['ttakji','waekong','deopseok']:
            owner='deopseok' if name=='deopseok' else 'waekong'
            for k in names:
                if k.startswith(('brow','sweat','cheek','ttakji_eye','ttakji_mouth')) and name!='deopseok' or k.startswith(owner+'_') and any(t in k for t in ('eye','mouth','brow','cheek')):
                    hidden|=lab==idx[k]
            bx,by=[(0,0),(368,339),(693,350),(315,185),(645,309)][i]
            if name!='deopseok' and i in [2,4]:bx,by=192,340
            texture=(bx,by,25,23)
        elif name=='desk' and i in [3,4]:
            hidden=np.isin(lab,[idx[k] for k in (['snip_1','snip_2','snip_3','gift'] if i==3 else ['pad','lunch','deopseok_paw_L','deopseok_paw_R','waekong_arm_L','waekong_arm_R'])]) & (y>=(824 if i==3 else 668))
            texture=(91,858,35,20) if i==3 else (518,770,22,16)
        elif name=='gift':
            hidden=(lab==idx['coin_3'])&(y>=657)
            texture=(557,756,30,27)
        elif name=='receipt':
            hidden=(lab==idx['scissors'])&(x>=433)&(x<495)&(y<570)
            texture=(469,479,22,13)
        # Extend slightly beneath overlapping limbs for small movements at the seam.
        if name in ['ttakji','waekong','deopseok','receipt','scissors','pencil','plate','perfume','coin','lunch','tail','gift','desk']:
            above=[idx[k] for k in order[order.index(name)+1:] if 'arm' in k or 'hand' in k or 'paw' in k or k in ['lunch','perfume','plate','scissors','coin_3','receipt','gift']]
            seam=nd.binary_dilation(mask,iterations=5)&np.isin(lab,above)&~hidden
        else:seam=np.zeros_like(mask)
        yy,xx=np.where(mask|hidden|seam)
        sx,sy=xx.min(),yy.min()
        sl=np.s_[sy:yy.max()+1,sx:xx.max()+1]
        rgba=np.zeros((*mask[sl].shape,4),np.uint8)
        rgba[mask[sl],:3]=patch[mask]
        if texture:
            tx,ty,w,h=texture
            rgba[hidden[sl],:3]=patch[ty+y[hidden]%h,tx+x[hidden]%w]
        if seam.any():
            near=nd.distance_transform_edt(~mask[sl],return_distances=False,return_indices=True)
            rgba[seam[sl],:3]=patch[sl][tuple(near[:,seam[sl]])]
        rgba[:,:,3]=255*(mask|hidden|seam)[sl]
        save(name,Image.fromarray(rgba),(sx,sy+500))
    return layers

def compose(layers,hide=(),moves=None):
    scene=Image.new('RGBA',(1080,1920))
    for layer in layers:
        k=layer['name']
        if k in hide:continue
        dx,dy=(moves or {}).get(k,(0,0))
        x,y=layer['xy']
        with Image.open(ROOT/layer['file']) as cel:
            scene.alpha_composite(cel.convert('RGBA'),(x+dx,y+dy))
    return scene.convert('RGB')

def verify(data):
    for p in STILLS:
        items=data[p.stem]
        for layer in items:
            assert sha(ROOT/layer['file'])==layer['sha256'],layer['name']
        result=compose(items)
        error=np.any(np.asarray(result)!=np.asarray(Image.open(p).convert('RGB')),axis=2)
        print(p.name,len(items),'layers,',error.sum(),'different pixels')
        assert not error.any()
if __name__=='__main__':
    import sys
    dest=ROOT/'layers.json'
    if '--verify' not in sys.argv:
        data={p.stem:export(i) for i,p in enumerate(STILLS,1)}
        dest.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    verify(json.loads(dest.read_text(encoding='utf-8')))
