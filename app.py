# -*- coding: utf-8 -*-
"""إنقاذ مملكة الاقترانات — لعبة تعليمية عربية."""
from pathlib import Path
import json
import numpy as np
import plotly.graph_objects as go
import streamlit as st
from PIL import Image, ImageDraw
from streamlit_drawable_canvas import st_canvas

BASE = Path(__file__).resolve().parent
ASSETS = BASE / "assets"
RUBA_IMAGE = ASSETS / "ruba.png"
CONCEPT_IMAGE = ASSETS / "kingdom_concept.png"

st.set_page_config(
    page_title="إنقاذ مملكة الاقترانات",
    page_icon="🏰",
    layout="wide",
    initial_sidebar_state="collapsed",
)

WORLDS = [
    {"name":"مملكة الثوابت","emoji":"🏘️","color":"#e9bd62","kind":"constant","formula":"ق(س) = ٣",
     "story":"اختفت القيم الثابتة من المملكة. أعيدي الخط الأفقي إلى مكانه ليعود الاستقرار إلى المملكة.",
     "hint":"قيمة ص لا تتغير مهما تغيّرت س؛ لذلك يكون التمثيل خطًا أفقيًا.",
     "question":"أي وصف يمثّل ق(س) = ٣؟","options":["خط أفقي عند ص = ٣","خط رأسي عند س = ٣","خط مائل يمر بنقطة الأصل"],"answer":0,
     "xlim":(-5,5),"ylim":(-2,7),"ticks":1},
    {"name":"وادي القيمة المطلقة","emoji":"💎","color":"#65cfc7","kind":"abs","formula":"ق(س) = |س|",
     "story":"تبعثرت بلورات الوادي. أعيدي رسم المنحنى ذي الرأس الحاد حتى تضيء البلورات من جديد.",
     "hint":"الناتج لا يكون سالبًا، والقيمتان عند س وعند −س متساويتان.",
     "question":"ما شكل منحنى ق(س) = |س|؟","options":["شكل حرف V ورأسه عند الأصل","قطع مكافئ مفتوح للأسفل","خط أفقي"],"answer":0,
     "xlim":(-5,5),"ylim":(-1,6),"ticks":1},
    {"name":"قلعة التربيعي","emoji":"🏯","color":"#c994e9","kind":"quad","formula":"ق(س) = س²",
     "story":"أُغلقت أبواب القلعة. أعيدي المنحنى التربيعي إلى موضعه لفتح البوابة.",
     "hint":"تربيع أي عدد حقيقي يعطي قيمة غير سالبة، وأصغر قيمة عند س = ٠.",
     "question":"إلى أي اتجاه يفتح منحنى ق(س) = س²؟","options":["إلى الأعلى","إلى الأسفل","إلى اليمين"],"answer":0,
     "xlim":(-3,3),"ylim":(-1,10),"ticks":1},
    {"name":"غابة التكعيبي","emoji":"🌳","color":"#8acb88","kind":"cubic","formula":"ق(س) = س³",
     "story":"ضاعت طرق الغابة. أعيدي المنحنى التكعيبي المار بنقطة الأصل لتعود المسارات واضحة.",
     "hint":"إشارة الناتج تتبع إشارة س، والاقتران متزايد ويمر بنقطة الأصل.",
     "question":"أي عبارة تصف ق(س) = س³؟","options":["دائمًا غير سالبة","متزايدة وتمر بنقطة الأصل","اقتران ثابت"],"answer":1,
     "xlim":(-2.2,2.2),"ylim":(-10,10),"ticks":1},
    {"name":"برج الأسي","emoji":"🗼","color":"#eda36e","kind":"exp","formula":"ق(س) = ٢^س",
     "story":"خفت نور البرج. أعيدي منحنى النمو الأسي لإضاءة القمة وإعادة النور إلى المملكة.",
     "hint":"عندما س = ٠ تكون القيمة ١، ومع زيادة س يتزايد الاقتران بسرعة.",
     "question":"ما قيمة ٢^٠؟","options":["٠","١","٢"],"answer":1,
     "xlim":(-4,4),"ylim":(-1,18),"ticks":1},
    {"name":"مكتبة اللوغاريتمات","emoji":"📚","color":"#86b5ef","kind":"log","formula":"ق(س) = لو₂(س)",
     "story":"اختفت مفاتيح المكتبة. أعيدي منحنى اللوغاريتم مع احترام مجاله حتى تُفتح الرفوف.",
     "hint":"مدخل اللوغاريتم يجب أن يكون موجبًا؛ أي إن المجال هو س > ٠.",
     "question":"ما مجال ق(س) = لو₂(س)؟","options":["جميع الأعداد الحقيقية","س > ٠","س < ٠"],"answer":1,
     "xlim":(0.08,8),"ylim":(-4,4),"ticks":1},
    {"name":"بوابة أكبر عدد صحيح","emoji":"🚪","color":"#e5a1b3","kind":"floor","formula":"ق(س) = [س]",
     "story":"البوابة الأخيرة مكوّنة من درجات. أعيدي رسم الدرجات الصحيحة لتكتمل رحلة الإنقاذ.",
     "hint":"[س] هو أكبر عدد صحيح لا يتجاوز س؛ مثلًا [٢٫٧] = ٢.",
     "question":"ما قيمة [٢٫٧]؟","options":["٢","٢٫٧","٣"],"answer":0,
     "xlim":(-4,4),"ylim":(-5,5),"ticks":1},
]

# ---------- State ----------
defaults = {
    "page":"home", "world":0, "unlocked":0, "completed":[],
    "drawn":[], "quizzed":[], "points":0, "show_solution":False,
    "last_scores":{}, "quiz_feedback":{}
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value.copy() if isinstance(value,(list,dict)) else value

# ---------- Styling ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800;900&display=swap');
html, body, [class*="css"] {font-family:'Cairo',sans-serif; direction:rtl;}
.stApp {background:radial-gradient(circle at 15% 10%,#f5eaff 0,#f4f0ff 32%,#edf5ff 72%,#fff5e9 100%);}
.block-container {max-width:1380px;padding-top:1.1rem;padding-bottom:3rem;}
.hero {background:linear-gradient(112deg,#241449,#57319a 58%,#9766bd);color:#fff;border:2px solid #e8c879;border-radius:26px;padding:24px 28px;box-shadow:0 12px 30px #38205b25;}
.hero h1 {font-size:clamp(1.7rem,3vw,2.65rem);font-weight:900;margin:0;}
.hero p {margin:.45rem 0 0;color:#f6eaff;font-size:1.02rem;}
.panel {background:#ffffffed;border:1px solid #e6d9fa;border-radius:22px;padding:18px 20px;box-shadow:0 7px 24px #3c28620c;margin-bottom:14px;}
.world-card {background:#fff;border:2px solid #e5d8f6;border-radius:18px;padding:13px 10px;text-align:center;min-height:128px;box-shadow:0 5px 16px #34205210;}
.world-card .emoji {font-size:2rem}.world-card .name {font-weight:900;color:#33205d;font-size:.92rem;margin-top:4px;}
.world-card .state {font-size:.76rem;color:#76668f;margin-top:3px;}
.section-title {font-weight:900;color:#43266f;font-size:1.25rem;margin:.2rem 0 .6rem;}
.muted {color:#766d88;font-size:.9rem;}
.formula {background:#f4edff;border:1px solid #e2d1fb;border-radius:15px;text-align:center;padding:13px;font-size:1.45rem;font-weight:900;color:#6842ad;margin:10px 0;}
.stButton>button {border-radius:13px!important;border:1px solid #d8c7f1!important;background:linear-gradient(90deg,#6844b6,#9168d4)!important;color:white!important;font-weight:800!important;min-height:2.7rem;}
.stButton>button:disabled {background:#c9c3d3!important;color:#f8f6fb!important;}
[data-testid='stMetric'] {background:#ffffffd9;padding:12px;border-radius:16px;border:1px solid #eadff8;}
div[data-testid="stProgress"] > div > div {background:linear-gradient(90deg,#8a5bc8,#e6bd65);}
</style>
""", unsafe_allow_html=True)

def f(kind, x):
    if kind == "constant": return np.full_like(x,3.0,dtype=float)
    if kind == "abs": return np.abs(x)
    if kind == "quad": return x*x
    if kind == "cubic": return x**3
    if kind == "exp": return 2.0**x
    if kind == "log": return np.log2(x)
    if kind == "floor": return np.floor(x)
    raise ValueError("نوع اقتران غير معروف")

def make_plot(world, show=True):
    xmin,xmax=world["xlim"]; ymin,ymax=world["ylim"]
    x=np.linspace(xmin,xmax,900)
    if world["kind"]=="log": x=x[x>0]
    y=f(world["kind"],x)
    fig=go.Figure()
    if show:
        if world["kind"]=="floor":
            fig.add_trace(go.Scatter(x=x,y=y,mode="lines",line=dict(color="#7546c5",width=4,shape="hv"),name="الاقتران"))
        else:
            fig.add_trace(go.Scatter(x=x,y=y,mode="lines",line=dict(color="#7546c5",width=4),name="الاقتران"))
    fig.update_layout(height=365,margin=dict(l=18,r=18,t=12,b=18),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="#fffdfd",
        font=dict(family="Cairo, Arial",color="#30234b"),showlegend=False,
        xaxis=dict(title="س",range=[xmin,xmax],dtick=world["ticks"],gridcolor="#e9e2f3",zerolinecolor="#76688b"),
        yaxis=dict(title="ص",range=[ymin,ymax],dtick=world["ticks"],gridcolor="#e9e2f3",zerolinecolor="#76688b"))
    return fig

def canvas_background(world,width=620,height=340):
    img=Image.new("RGB",(width,height),"#fffdfd")
    d=ImageDraw.Draw(img)
    xmin,xmax=world["xlim"]; ymin,ymax=world["ylim"]
    for i in range(11):
        xx=round(i*(width-1)/10); d.line((xx,0,xx,height),fill="#eee8f5",width=1)
    for i in range(9):
        yy=round(i*(height-1)/8); d.line((0,yy,width,yy),fill="#eee8f5",width=1)
    xzero=round((0-xmin)/(xmax-xmin)*(width-1)) if xmin<=0<=xmax else None
    yzero=round((ymax-0)/(ymax-ymin)*(height-1)) if ymin<=0<=ymax else None
    if xzero is not None: d.line((xzero,0,xzero,height),fill="#837795",width=2)
    if yzero is not None: d.line((0,yzero,width,yzero),fill="#837795",width=2)
    d.text((width-28,height-24),"س",fill="#45365f")
    d.text((8,7),"ص",fill="#45365f")
    return img

def score_drawing(image_data,world,width=620,height=340):
    """مقياس تقريبي لقرب أثر الرسم من نقاط المنحنى؛ ليس تصحيحًا رياضيًا كاملًا."""
    if image_data is None: return 0
    arr=np.asarray(image_data).astype(np.uint8)
    if arr.ndim!=3 or arr.shape[2]<3: return 0
    rgb=arr[:,:,:3].astype(int)
    # لون القلم بنفسجي؛ استبعاد خلفية الشبكة والمحاور قدر الإمكان.
    ink=(rgb[:,:,2] > rgb[:,:,0]+18) & (rgb[:,:,2] > 105) & (rgb[:,:,0] < 220)
    yy,xx=np.where(ink)
    if len(xx)<20: return 0
    xmin,xmax=world["xlim"]; ymin,ymax=world["ylim"]
    xs=np.linspace(xmin,xmax,1800)
    if world["kind"]=="log": xs=xs[xs>0]
    ys=f(world["kind"],xs)
    px=(xs-xmin)/(xmax-xmin)*(width-1)
    py=(ymax-ys)/(ymax-ymin)*(height-1)
    valid=(py>=2)&(py<height-2)
    px,py=px[valid],py[valid]
    # مسافة أقرب نقطة مرسومة إلى عينات المنحنى
    covered=0
    for a,b in zip(px[::3],py[::3]):
        if np.any((xx-a)**2+(yy-b)**2 <= 13**2): covered+=1
    return int(round(100*covered/max(1,len(px[::3]))))

def reset_game():
    for key,value in defaults.items():
        st.session_state[key]=value.copy() if isinstance(value,(list,dict)) else value

def go(page):
    st.session_state.page=page

def save_progress():
    return {
        "game":"إنقاذ مملكة الاقترانات","character":"ربى",
        "points":st.session_state.points,
        "unlocked_worlds":st.session_state.unlocked+1,
        "completed_worlds":[WORLDS[i]["name"] for i in st.session_state.completed],
        "drawing_stamps":[WORLDS[i]["name"] for i in st.session_state.drawn],
        "knowledge_stamps":[WORLDS[i]["name"] for i in st.session_state.quizzed],
    }

# ---------- Header ----------
st.markdown('<div class="hero"><h1>🏰 إنقاذ مملكة الاقترانات</h1><p>مغامرة رياضية تفاعلية مع ربى • سبعة عوالم • ارسمِي، فكّري، وأنقذي المملكة!</p></div>',unsafe_allow_html=True)
st.write("")
m1,m2,m3=st.columns(3)
m1.metric("⭐ رصيد النقاط",st.session_state.points)
m2.metric("🏅 العوالم المنقذة",f"{len(st.session_state.completed)} / 7")
m3.metric("🔓 العوالم المفتوحة",f"{st.session_state.unlocked+1} / 7")
st.progress(len(st.session_state.completed)/7)

# ---------- Home ----------
if st.session_state.page=="home":
    hero_left,hero_right=st.columns([1.05,1.4],gap="large")
    with hero_left:
        if RUBA_IMAGE.exists():
            st.image(str(RUBA_IMAGE),use_container_width=True,caption="ربى — حارسة مملكة الاقترانات")
        st.markdown('<div class="panel"><div class="section-title">📜 حكاية المملكة</div>انتشرت قوى الفوضى في مملكة الاقترانات، فاختفت الرسوم وتعطلت البوابات. ترافقكِ ربى في رحلة عبر سبعة عوالم؛ وفي كل عالم تنفذين تحدّي الرسم وتجيبين عن سؤال رياضي لاستعادة ختمه.</div>',unsafe_allow_html=True)
    with hero_right:
        if CONCEPT_IMAGE.exists():
            st.image(str(CONCEPT_IMAGE),use_container_width=True)
        st.markdown('<div class="panel"><div class="section-title">🎮 كيف تلعبين؟</div>١. افتحي العالم المتاح بالترتيب.<br>٢. اقرئي القصة والقانون والتلميح.<br>٣. ارسمي الاقتران على الشبكة ثم سلّمي الرسم.<br>٤. أجيبي عن سؤال المعرفة.<br>٥. اجمعي ختمَي الرسم والمعرفة لإنقاذ العالم وفتح التالي.</div>',unsafe_allow_html=True)
    a,b,c=st.columns(3)
    with a:
        if st.button("🚀 ابدأي المغامرة",use_container_width=True): go("map"); st.rerun()
    with b:
        if st.button("📖 قواعد اللعبة",use_container_width=True): go("rules"); st.rerun()
    with c:
        if st.button("🏆 لوحة الإنجاز",use_container_width=True): go("achievements"); st.rerun()

# ---------- Rules ----------
elif st.session_state.page=="rules":
    st.markdown('<div class="panel"><div class="section-title">📖 قواعد اللعبة</div><p>هدفكِ إنقاذ العوالم السبعة. لا يُفتح العالم التالي إلا بعد اكتساب ختم الرسم وختم المعرفة في العالم الحالي.</p><ul><li>ختم الرسم: ١٠ نقاط عند بلوغ نتيجة التتبّع التقريبية ٣٤٪ أو أكثر.</li><li>ختم المعرفة: ٥ نقاط عند الإجابة الصحيحة.</li><li>المحاولة الخاطئة لا تخصم نقاطًا؛ يمكنكِ المحاولة مرة أخرى.</li><li>يمكن إظهار الحل بعد المحاولة لمقارنة رسمك بالمنحنى.</li><li>مقياس الرسم تقريبي ويقيس قرب الخط المرسوم من المنحنى، وليس بديلًا عن تقييم المعلمة.</li></ul><b>المجموع الممكن: ١٠٥ نقاط.</b> <span class="muted">(٧ عوالم × ١٥ نقطة)</span></div>',unsafe_allow_html=True)
    if st.button("العودة إلى الواجهة الرئيسية"): go("home"); st.rerun()

# ---------- Map ----------
elif st.session_state.page=="map":
    st.markdown('<div class="section-title">🗺️ خريطة مملكة الاقترانات</div>',unsafe_allow_html=True)
    cols=st.columns(4)
    for i,w in enumerate(WORLDS):
        status="🏆 منقَذ" if i in st.session_state.completed else ("✨ متاح" if i<=st.session_state.unlocked else "🔒 مغلق")
        with cols[i%4]:
            st.markdown(f'<div class="world-card" style="border-color:{w["color"]}"><div class="emoji">{w["emoji"]}</div><div class="name">{w["name"]}</div><div class="state">{status}</div></div>',unsafe_allow_html=True)
            pic=ASSETS/f"world_{i+1}.png"
            if pic.exists(): st.image(str(pic),use_container_width=True)
            if st.button("دخول العالم" if i<=st.session_state.unlocked else "مغلق",key=f"enter_{i}",disabled=i>st.session_state.unlocked,use_container_width=True):
                st.session_state.world=i; go("world"); st.rerun()
    st.write("")
    if st.button("⬅ العودة إلى الرئيسية"): go("home"); st.rerun()

# ---------- World ----------
elif st.session_state.page=="world":
    idx=int(st.session_state.world); w=WORLDS[idx]
    top1,top2=st.columns([3,1])
    with top1: st.markdown(f'<div class="section-title">{w["emoji"]} {w["name"]}</div>',unsafe_allow_html=True)
    with top2:
        if st.button("🗺️ خريطة العوالم",use_container_width=True): go("map"); st.rerun()
    left,right=st.columns([0.92,1.55],gap="large")
    with left:
        st.markdown('<div class="panel">',unsafe_allow_html=True)
        if RUBA_IMAGE.exists(): st.image(str(RUBA_IMAGE),width=175)
        st.markdown("**ربى — حارسة المملكة**")
        st.markdown(f"**📜 المهمة**  \n{w['story']}")
        st.markdown(f'<div class="formula">{w["formula"]}</div>',unsafe_allow_html=True)
        st.markdown(f"**💡 تلميح**  \n{w['hint']}")
        st.markdown("</div>",unsafe_allow_html=True)
        st.markdown('<div class="panel">',unsafe_allow_html=True)
        st.markdown("### 🧩 سؤال المعرفة")
        st.write(w["question"])
        choice=st.radio("اختاري الإجابة:",w["options"],key=f"choice_{idx}",index=None)
        if st.button("تحققي من الإجابة",key=f"check_{idx}",use_container_width=True):
            if idx in st.session_state.quizzed:
                st.session_state.quiz_feedback[idx]="سبق أن حصلتِ على ختم المعرفة لهذا العالم."
            elif choice is None:
                st.session_state.quiz_feedback[idx]="اختاري إجابة أولًا."
            elif w["options"].index(choice)==w["answer"]:
                st.session_state.quizzed.append(idx)
                st.session_state.points+=5
                st.session_state.quiz_feedback[idx]="صحيح! حصلتِ على ٥ نقاط وختم المعرفة."
            else:
                st.session_state.quiz_feedback[idx]="ليست الإجابة الصحيحة. راجعي التلميح ثم حاولي مجددًا."
            st.rerun()
        if idx in st.session_state.quiz_feedback:
            msg=st.session_state.quiz_feedback[idx]
            if idx in st.session_state.quizzed: st.success(msg)
            elif "أولًا" in msg: st.warning(msg)
            else: st.error(msg)
        if idx in st.session_state.quizzed: st.success("✓ ختم المعرفة مكتسب")
        st.markdown("</div>",unsafe_allow_html=True)

    with right:
        st.markdown('<div class="panel">',unsafe_allow_html=True)
        st.markdown("### ✍️ تحدّي الرسم")
        st.write("ارسمي شكل الاقتران على الشبكة. لن يظهر المنحنى المرجعي إلا بعد أن تسلّمي محاولتك أو تختاري إظهار الحل.")
        bg=canvas_background(w)
        canvas=st_canvas(
            fill_color="rgba(120,70,190,0.0)",stroke_width=5,stroke_color="#7b42c5",
            background_image=bg,update_streamlit=True,height=340,width=620,
            drawing_mode="freedraw",display_toolbar=True,key=f"draw_canvas_{idx}"
        )
        x1,x2=st.columns(2)
        with x1:
            if st.button("📨 تسليم الرسم",key=f"submit_drawing_{idx}",use_container_width=True):
                score=score_drawing(canvas.image_data,w)
                st.session_state.last_scores[idx]=score
                if score>=34:
                    if idx not in st.session_state.drawn:
                        st.session_state.drawn.append(idx); st.session_state.points+=10
                    st.session_state.quiz_feedback.pop(f"draw_{idx}",None)
                else:
                    st.session_state.quiz_feedback[f"draw_{idx}"]=f"التتبّع الحالي {score}٪. حاولي تقريب الخط من شكل الاقتران."
                st.rerun()
        with x2:
            if st.button("👁 إظهار الحل",key=f"show_solution_{idx}",use_container_width=True):
                st.session_state.show_solution=not st.session_state.show_solution
                st.rerun()
        if idx in st.session_state.last_scores:
            score=st.session_state.last_scores[idx]
            st.caption(f"نتيجة التتبّع التقريبية: {score}٪")
            if idx in st.session_state.drawn: st.success("✓ ختم الرسم مكتسب — ١٠ نقاط")
            else: st.warning(st.session_state.quiz_feedback.get(f"draw_{idx}","أعيدي المحاولة لتحسين الرسم."))
        if st.session_state.show_solution:
            st.markdown("**المنحنى المرجعي للمقارنة:**")
            st.plotly_chart(make_plot(w,True),use_container_width=True,config={"displayModeBar":False})
        else:
            st.plotly_chart(make_plot(w,False),use_container_width=True,config={"displayModeBar":False})
        st.markdown("</div>",unsafe_allow_html=True)

    if idx in st.session_state.drawn and idx in st.session_state.quizzed and idx not in st.session_state.completed:
        if st.button("🏆 إنقاذ العالم وفتح العالم التالي",use_container_width=True):
            st.session_state.completed.append(idx)
            st.session_state.unlocked=min(6,max(st.session_state.unlocked,idx+1))
            st.session_state.show_solution=False
            st.balloons()
            if len(st.session_state.completed)==7: go("achievements")
            else: go("map")
            st.rerun()
    elif idx in st.session_state.completed:
        st.success("تم إنقاذ هذا العالم! يمكنكِ مراجعة التحدي في أي وقت.")
    else:
        st.info("لإنقاذ العالم، احصلي على ختم الرسم وختم المعرفة.")

# ---------- Achievements ----------
elif st.session_state.page=="achievements":
    st.markdown('<div class="section-title">🏆 لوحة الإنجاز</div>',unsafe_allow_html=True)
    st.markdown(f'<div class="panel"><h2>رصيدكِ: {st.session_state.points} نقطة</h2><p>الأختام المكتسبة: {len(st.session_state.completed)} من ٧</p></div>',unsafe_allow_html=True)
    for i,w in enumerate(WORLDS):
        c1,c2,c3=st.columns([2,1,1])
        c1.write(f"{w['emoji']} **{w['name']}**")
        c2.write("✓ الرسم" if i in st.session_state.drawn else "— الرسم")
        c3.write("✓ المعرفة" if i in st.session_state.quizzed else "— المعرفة")
    if len(st.session_state.completed)==7:
        st.balloons()
        st.markdown('<div class="hero"><h1>👑 انتصار المملكة!</h1><p>أنقذتِ العوالم السبعة وأعدتِ النظام إلى مملكة الاقترانات. أنتِ منقذة المملكة!</p></div>',unsafe_allow_html=True)
    st.download_button("⬇ تنزيل سجل الإنجاز",data=json.dumps(save_progress(),ensure_ascii=False,indent=2),file_name="سجل_إنقاذ_مملكة_الاقترانات.json",mime="application/json",use_container_width=True)
    if st.button("⬅ العودة إلى الرئيسية"): go("home"); st.rerun()

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("## 🎒 حقيبة ربى")
    st.metric("النقاط",st.session_state.points)
    st.metric("الأختام",f"{len(st.session_state.completed)} / ٧")
    st.divider()
    st.markdown("### 📚 تذكير سريع")
    st.write("• الثابت: خط أفقي")
    st.write("• القيمة المطلقة: شكل V")
    st.write("• التربيعي: قطع مكافئ")
    st.write("• التكعيبي: منحنى على شكل S")
    st.write("• الأسي: نمو سريع")
    st.write("• اللوغاريتمي: المجال س > ٠")
    st.write("• أكبر عدد صحيح: درجات")
    st.divider()
    if st.button("إعادة اللعبة من البداية",use_container_width=True):
        reset_game(); st.rerun()
