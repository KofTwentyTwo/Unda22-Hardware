// Unda22 hardware studies. All panel coordinates in mm, time in 1/30 s.
// Original drawings are proposed product designs. Display footage comes from the native app.
using System;
using System.IO;
using System.Text;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Diagnostics;
using System.Globalization;
using System.Runtime.InteropServices;
using System.Collections.Generic;

class Scope {
 static Color K(int r,int g,int b){return Color.FromArgb(r,g,b);}
 static Color Fade(Color c,double a){return Color.FromArgb((int)(255*Sat(a)+.5),c);}
 static double Sat(double x){return x<0?0:x>1?1:x;}
 static Graphics G;
 static void Quality(Graphics g){
   g.SmoothingMode=SmoothingMode.HighQuality;g.PixelOffsetMode=PixelOffsetMode.Half;
   g.InterpolationMode=InterpolationMode.HighQualityBilinear;
   g.CompositingQuality=CompositingQuality.HighSpeed;
 }
 static void Bar(float x,float y,float x2,float y2,float size,Color c){
   using(var p=new Pen(c,size)){p.StartCap=LineCap.Round;p.EndCap=LineCap.Round;G.DrawLine(p,x,y,x2,y2);}
 }
 static void Ring(float x,float y,float r,float w,Color c){using(var p=new Pen(c,w))G.DrawEllipse(p,x-r,y-r,r*2,r*2);}
 static readonly FontFamily sans=new FontFamily("Segoe UI Semibold"),regular=new FontFamily("Segoe UI"),lcd=new FontFamily("Consolas");
 static void Text(string s,float x,float y,float em,Color c,bool center=true,FontFamily face=null,float spacing=0){
   if(face==null)face=sans;
   using(var path=new GraphicsPath(FillMode.Winding))
   using(var ink=new SolidBrush(c)){
     var fmt=StringFormat.GenericTypographic;
     if(spacing==0)path.AddString(s,face,0,em,new PointF(0,0),fmt);
     else {
       float xo=0;
       foreach(char v in s){
         if(v==' '){xo+=.38f*em+spacing;continue;}
         using(var piece=new GraphicsPath()){
          piece.AddString(v.ToString(),face,0,em,new PointF(xo,0),fmt);
          path.AddPath(piece,false);xo=piece.GetBounds().Right+spacing;
         }
       }
     }
     RectangleF bounds=path.GetBounds();
     using(var m=new Matrix(1,0,0,1,x-bounds.X-(center?bounds.Width/2:0),y-bounds.Y-bounds.Height/2))path.Transform(m);
     G.FillPath(ink,path);
   }
 }
 static Process FF(string cmd,bool write){
   var info=new ProcessStartInfo("ffmpeg","-v error -nostdin "+cmd);
   info.UseShellExecute=false;info.CreateNoWindow=true;
   info.RedirectStandardOutput=!write;info.RedirectStandardInput=write;
   return Process.Start(info);
 }
 static float[] samples;
 static int frame;
 static Bitmap scope=new Bitmap(1536,464,PixelFormat.Format32bppPArgb);
 static int lastScope=-1;
 static Bitmap DrawScope(){
    if(lastScope==frame)return scope; lastScope=frame;
    Graphics old=G;
    using(G=Graphics.FromImage(scope)){
      Quality(G);G.Clear(K(4,14,16));Color grid=K(30,53,51);
      for(int i=0;i<13;i++)Bar(50+78*i,16,50+78*i,448,1.35f,grid);
      for(int i=0;i<9;i++)Bar(50,32+i*50,986,32+i*50,1.35f,grid);
      Bar(50,132,986,132,2.1f,K(52,78,74));Bar(50,332,986,332,2.1f,K(52,78,74));
      Text("L",23,132,23,K(149,207,200));Text("R",23,332,23,K(249,194,132));
      float cx=1273,cy=232,r=197;Ring(cx,cy,r,2.2f,K(68,101,91));Ring(cx,cy,r/2,1.5f,grid);
      for(int i=0;i<8;i++){
         float u=(float)Math.Cos(Math.PI*i/4),v=(float)Math.Sin(Math.PI*i/4);
         Bar(cx,cy,cx+u*(r+12),cy+v*(r+12),2,grid);
      }
      Text("L",1503,232,22,K(177,193,187));Text("R",1273,13,22,K(177,193,187));
      int end=frame*3200;
      // Trigger the two traces at the same positive crossing near the start of this 32 ms window.
      int begin=end-3072;
      for(int p=begin;p<begin+700;p++)if(samples[Math.Max(0,2*p)]<0&&samples[Math.Max(0,2*p+2)]>=0){begin=p;break;}
      for(int ch=0;ch<2;ch++){
        var points=new PointF[1152];
        for(int j=0;j<points.Length;j++){
           float value=samples[Math.Max(0,(begin+2*j)*2+ch)];
           points[j]=new PointF(50+j*(936/1151f),132+ch*200-148*value);
        }
        Color c=ch==0?K(117,255,185):K(255,187,88);
        using(var pen=new Pen(Fade(c,.12),10)){pen.LineJoin=LineJoin.Round;G.DrawLines(pen,points);}
        using(var pen=new Pen(c,4.2f)){pen.LineJoin=LineJoin.Round;G.DrawLines(pen,points);}
      }
      for(int j=6;j>=0;j--){
        var pts=new PointF[660];
        for(int i=0;i<pts.Length;i++){
           int k=Math.Max(0,(end-j*1500-1980+i*3)*2);
           float l=samples[k],a=samples[k+1];
           pts[i]=new PointF(cx+l*247,cy-a*247);
        }
        using(var pen=new Pen(Fade(K(116,252,184),.62*Math.Exp(-j*.48)),3.1f)){pen.LineJoin=LineJoin.Round;G.DrawLines(pen,pts);}
      }
    }
    G=old;return scope;
 }

   static void Main(string[] args) {
      CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
      byte[] bytes=File.ReadAllBytes("long/master.f32");samples=new float[bytes.Length/4];
      Buffer.BlockCopy(bytes,0,samples,0,bytes.Length);
      using(var encoder=FF("-n -f rawvideo -s:v 1536x464 -r 30 -pix_fmt bgra -i pipe:0 -map_metadata -1 -vf scale=out_color_matrix=bt709:out_range=limited,format=yuv420p,setsar=1 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -threads 8 -crf 10 -preset veryfast -g 1 -an long/scope.mp4",true)){
        using(var input=encoder.StandardInput.BaseStream){
          byte[] scratch=new byte[1536*464*4];
          for(int i=0;i<4320;i++){
            frame=i;
            Bitmap b=DrawScope();
            BitmapData bits=b.LockBits(new Rectangle(0,0,1536,464),ImageLockMode.ReadOnly,PixelFormat.Format32bppPArgb);
            Marshal.Copy(bits.Scan0,scratch,0,scratch.Length);b.UnlockBits(bits);input.Write(scratch,0,scratch.Length);
          }
        }
        encoder.WaitForExit();if(encoder.ExitCode!=0)throw new Exception("Encoding failed.");
      }

   }
}
