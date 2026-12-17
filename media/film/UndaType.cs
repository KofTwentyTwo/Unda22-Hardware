// Copyright (c) 2026 James Maes (KofTwentyTwo)
// SPDX-License-Identifier: MIT
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;

internal static class UndaType
{
    const int W=1920, H=1080, fps=30;
    const string display = "Segoe UI", semibold = "Segoe UI Semibold";

    static readonly Color white = Color.FromArgb(255,250,244),
        ink = Color.FromArgb(5,6,12),
        amber = Color.FromArgb(255,188,117),
        silver = Color.FromArgb(231,233,241);
    static float t;
    static Graphics g;
    static readonly Dictionary<string,GraphicsPath> paths = new Dictionary<string,GraphicsPath>();
    static readonly Dictionary<string,FontFamily> fonts = new Dictionary<string,FontFamily>();
    static float Sat(float x) { return Math.Min(1,Math.Max(0,x)); }
    static float S(float x) { x=Sat(x); return x*x*(3-2*x); }
    static float Phase(float from,float to) { return S((t-from)/(to-from)); }
    static Color Fade(Color c,float a) { return Color.FromArgb((int)(255*Sat(a)+.5f),c); }
    static void Panel(float a,Color c) { if(a<=0)return; using(var b=new SolidBrush(Fade(c,a))) g.FillRectangle(b,0,0,W,H); }
    static void Shade(float x1,float y1,float x2,float y2,Color from,Color to) {
        using(var b=new LinearGradientBrush(new PointF(x1,y1),new PointF(x2,y2),from,to))
            g.FillRectangle(b,x1,y1,x2==x1 ? W+2 : x2-x1,y2==y1 ? H+2 : y2-y1);
    }
    static GraphicsPath Lettering(string s,string family,float em,float track) {
        string k=family+" "+em+" "+track+" "+s;
        GraphicsPath path;
        if(paths.TryGetValue(k,out path)) return path;
        if(!fonts.ContainsKey(family)) fonts[family]=new FontFamily(family);
        FontFamily font=fonts[family];
        path=new GraphicsPath(FillMode.Winding);
        using(var fmt=(StringFormat)StringFormat.GenericTypographic.Clone()){
            fmt.FormatFlags|=StringFormatFlags.MeasureTrailingSpaces;
            if(track==0) path.AddString(s,font,0,em,new PointF(0,0),fmt);
            else using(var face=new Font(font,em,FontStyle.Regular,GraphicsUnit.Pixel)){
                float x=0;
                for(int i=0;i<s.Length;i++){
                    string letter=s.Substring(i,1);
                    path.AddString(letter,font,0,em,new PointF(x,0),fmt);
                    x+=g.MeasureString(letter,face,PointF.Empty,fmt).Width+track;
                }
            }
        }
        float baseline=(float)font.GetCellAscent(FontStyle.Regular)/font.GetEmHeight(FontStyle.Regular)*em;
        using(var tr=new Matrix(1,0,0,1,-path.GetBounds().Left,-baseline)) path.Transform(tr);
        paths.Add(k,path);
        return path;
    }
    // All coordinates refer to the baseline. Paths permit subpixel easing.
    static void Type(string s,string face,float em,float track,float x,float y,Color c,float a,bool centered=false){
        if(a<=0) return;
        var path=Lettering(s,face,em,track);
        if(centered) x-=path.GetBounds().Width*.5f;
        var old=g.Save();
        g.TranslateTransform(x,y);
        using(var brush=new SolidBrush(Fade(c,a))) g.FillPath(brush,path);
        g.Restore(old);
    }
    static void Line(string s,string face,float em,float track,float x,float y,Color c,float start,float end,bool centered=false){
        float u=Phase(start,start+.65f);
        float a=u*(1-Phase(end-.45f,end));
        Type(s,face,em,track,x,y+20*(1-u)*(1-u),c,a,centered);
    }
    static void Brand(float x,float y,float em,float a,bool centered=false){
        var name=Lettering("Unda",semibold,em,-em*.045f);
        var num=Lettering("22",semibold,em,-em*.045f);
        float dx=name.GetBounds().Width+em*.081f;
        if(centered) x-=(dx+num.GetBounds().Width)*.5f;
        Type("Unda",semibold,em,-em*.045f,x,y,white,a);
        Type("22",semibold,em,-em*.045f,x+dx,y,amber,a);
    }
    // Official vector mark from the title strip in MainWindow.xaml.
    static void Mark(float x,float y,float scale,float a) {
        if(a<=0)return;
        var old=g.Save();
        g.TranslateTransform(x-24*scale,y-24*scale);
        g.ScaleTransform(scale,scale);
        using(var p=new Pen(Fade(amber,a),3.8f)) {
            p.StartCap=p.EndCap=LineCap.Round; p.LineJoin=LineJoin.Round;
            g.DrawArc(p,6,7,36,36,180,180);
            g.DrawBeziers(p,new PointF[]{new PointF(3,30),new PointF(15,30),new PointF(18,22),new PointF(28,25),new PointF(34,27),new PointF(36,30),new PointF(45,30)});
            g.DrawBezier(p,11,37,23,37,25,31,37,36);
            g.DrawLine(p,19,43,29,41);
        }
        g.Restore(old);
    }
    static void RequireFit(string s,string family,float em,float spacing,float width) {
        if(Lettering(s,family,em,spacing).GetBounds().Width>width)
            throw new InvalidDataException("Shorten the line or split this cue: "+s);
    }
    static void Rule(float x, float y, float a, float b, Color c, float v, float width=3f) {
        if(v<=0)return;
        using(var p=new Pen(Fade(c,Sat(v*4)),width)){
            p.LineJoin=LineJoin.Round;p.StartCap=p.EndCap=LineCap.Round;
            g.DrawLine(p,x,y,x+(a-x)*Sat(v),y+(b-y)*Sat(v));
        }
    }
    static void Dock(string title,float start,float end) {
        bool open=start<96;
        Shade(-1,-1,973,-1,Fade(ink,.955f),Fade(ink,0));
        string[] body=open?new[]{"Power and audio follow","separate paths inside."}:
            new[]{"One lead for power.","One for each speaker."};
        RequireFit(title,semibold,55,-1,765);
        Line(title,semibold,55,-1,102,476,white,start,end);
        for(int i=0;i<2;i++)Line(body[i],display,43,-.5f,104,559+i*56,silver,start+.27f+i*.08f,end);
    }
    static void Overlay(){
        if(t>81&&t<86){
            float a=Phase(81.15f,81.86f)*(1-Phase(85,85.65f));
            // The 90 mm lens at 740 mm is conformed to a 1456 px image.
            float px=1456f*90f/(36f*740f);
            foreach(float mm in new[]{-104f,-6f,88f}){
                float x=960+mm*px;
                foreach(float y in new[]{86f,355f,590f,808f})
                    Rule(x,y-26,x,y+24,amber,a,2.7f);
            }
        }
        if(t>=115 || (t>=3.5f && t<8) || (t>=61 && t<70))return;
        string tag=t<3.5f?"VU":t<18?"CORE":t<22?"CORE   /   HEADPHONE DRIVER":t<29?"VU   /   DRIVER BOARD":t<35?"VU   /   ASSEMBLY":t<40.5f?"CORE   +   VU":t<45?"24 BANDS":t<50?"SPECTRUM":t<55?"OSCILLOSCOPE   +   VECTORSCOPE":t<61?"ENGINEERING DESK":t<76?"PLAYER":t<81?"PLAYER   +   AMP":t<86?"FRONT VIEW":t<92?"POWER":t<101?"REAR VIEW":t<106?"AMP   +   MONITOR":t<111?"RACK   /   3U":"LISTENING ROOM";
        Shade(-1,-1,-1,164,Fade(ink,.78f),Fade(ink,0));
        Type(tag,semibold,28,2,91,76,amber,.98f);
    }
    static void Draw(string[] cue) {
        float start=float.Parse(cue[0],CultureInfo.InvariantCulture);
        float end=float.Parse(cue[1],CultureInfo.InvariantCulture);
        if(t<start||t>=end)return;
        string kind=cue[2],txt=cue[3],detail=cue[4];
        float opacity=Phase(start,start+.5f)*(1-Phase(end-.36f,end));
        if(kind=="open") {
            Shade(-1,-1,975,-1,Fade(ink,.81f*opacity),Fade(ink,0));
            float u=Phase(start+.02f,start+.77f);
            Brand(106,513+21*(1-u)*(1-u),174,u*(1-Phase(end-.69f,end-.08f)));
            RequireFit(txt,display,46,0,661);
            Line(txt,display,46,0,110,612,white,start+.48f,end-.02f);
        } else if(kind=="end") {
            float a=Phase(start,start+.6f);
            Shade(-1,-1,1124,-1,Fade(ink,.978f*a),Fade(ink,0));
            Mark(443,301,2.13f,a);
            Brand(443,491,148,Phase(start+.04f,start+.63f),true);
            RequireFit(txt,display,38,0,754);
            RequireFit(detail,semibold,36,0,759);
            Line(txt,display,38,0,443,589,white,start+.35f,end+.65f,true);
            Line(detail,semibold,36,0,443,667,amber,start+.53f,end+.65f,true);
            Line("James Maes  ·  KofTwentyTwo",display,31,.4f,443,826,silver,start+.62f,end+.65f,true);
        } else {
            bool two=kind=="pair";
            if(kind=="routing"){Dock(txt,start,end);return;}
            float em=txt.Length>43?54:59;
            float yy=(t>=81&&t<86)?955:895;
            if(t>=35&&t<40.5f)yy=937;
            if(t>=29&&t<35)yy=931;
            if(t>=45&&t<55)yy=923;
            if(t>=101&&t<111)yy=917;
            if(kind=="detail")yy=895;
            Shade(-1,two?578:yy-233,-1,yy-40,Fade(ink,0),Fade(ink,.84f*opacity));
            Shade(-1,yy-40,-1,1082,Fade(ink,.84f*opacity),Fade(ink,.94f*opacity));
            RequireFit(txt,semibold,em,-.84f,1740);
            Line(txt,semibold,em,-.84f,960,two?807:yy,white,start,end,true);
            if(two)Line(detail,display,45,0,960,892,amber,start+.25f,end,true);
        }
    }

    // Read one decoded frame at a time. No desktop, playback device or network calls.
    public static void Main(string[] args) {
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        string[][] cues=Array.ConvertAll(File.ReadAllLines(args[0]),line=>line.Split('\t'));
        int count=int.Parse(args[1]);
        var pixels=new byte[W*H*4];
        var pin=GCHandle.Alloc(pixels,GCHandleType.Pinned);
        try {
            using(var frame=new Bitmap(W,H,W*4,PixelFormat.Format32bppPArgb,pin.AddrOfPinnedObject()))
            using(g=Graphics.FromImage(frame))
            using(var input=Console.OpenStandardInput())
            using(var output=Console.OpenStandardOutput()) {
                g.SmoothingMode=SmoothingMode.HighQuality;
                g.PixelOffsetMode=PixelOffsetMode.Half;
                for(int i=0;i<count;i++) {
                    for(int offset=0;offset<pixels.Length;) {
                        int n=input.Read(pixels,offset,pixels.Length-offset);
                        if(n==0)throw new EndOfStreamException("Missing picture at frame "+i);
                        offset+=n;
                    }
                    t=(float)i/fps;
                    foreach(var cue in cues)Draw(cue);
                    Overlay();
                    Panel(1-Phase(-.17f,.66f),Color.Black);
                    Panel(Phase((float)count/fps-.75f,(float)count/fps-.08f),Color.Black);
                    g.Flush(FlushIntention.Sync);
                    output.Write(pixels,0,pixels.Length);
                }
            }
        } finally {
            foreach(var path in paths.Values)path.Dispose();
            foreach(var font in fonts.Values)font.Dispose();
            pin.Free();
        }
    }
}
