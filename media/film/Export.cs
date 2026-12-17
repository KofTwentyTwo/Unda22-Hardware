using System;
using System.Numerics;
using System.IO;
using System.Diagnostics;
using System.Reflection;
using System.Runtime.InteropServices;
using Unda22.Core;
using Unda22.Graphics;
using Vortice.Direct3D;
using Vortice.Direct3D11;
using Vortice.DXGI;
using MapFlags = Vortice.Direct3D11.MapFlags;
class Export {
 const int fps=30, W=1536, H=464, rate=96000, each=rate/fps, start=496, len=144;
 const string Lib="unda22_engine.dll";
 [DllImport(Lib)] static extern int unda22_create(uint v, out nint e);
 [DllImport(Lib)] static extern int unda22_start_rate(nint e, ulong seed, uint r);
 [DllImport(Lib)] static extern int unda22_render(nint e, [Out] float[] data, nuint capacity, uint frames);
 [DllImport(Lib)] static extern uint unda22_event(nint e);
 [DllImport(Lib)] static extern int unda22_destroy(ref nint e);
 static void Require(int hr) { if(hr!=0)throw new Exception("Engine status "+hr); }
 static SceneFrame[][] timeline=new SceneFrame[3][] { new SceneFrame[len*fps],new SceneFrame[len*fps],new SceneFrame[len*fps] };
 static string folder;
 static void Generate() {
    var meter = new SpectrumMeter(rate,false); var vu=new StereoVu(rate,false); var motion=new SceneMotion();
    Require(unda22_create(1,out var e)); Require(unda22_start_rate(e,22,rate));
    try {
       using var csv=File.CreateText(folder+"/clock.csv");csv.WriteLine("index,position,note,x,y");
       using var audio=File.Create(folder+"/master.f32");
       var data=new float[2*each];
       for(int tick=1;tick<=(start+len)*fps;tick++){
          Require(unda22_render(e,data,(nuint)data.Length,each));
          int index=tick-start*fps;
          if(index>0)audio.Write(MemoryMarshal.AsBytes<float>(data.AsSpan()));
          if(index < -45*fps || index>=len*fps)continue;
          uint word=unda22_event(e);ulong pos=(ulong)tick*each;
          var info=new PlaybackInfo{Position=pos,Active=1,SourceRate=rate,State=PlaybackState.Playing,MusicalEvent=word};
          var frame=motion.Sample(info,W,H,false);
          meter.Samples[data.Length..].CopyTo(meter.Samples);
          data.AsSpan().CopyTo(meter.Samples[^data.Length..]);meter.Samples.CopyTo(vu.Samples);
          var needles=vu.Analyze(pos);var bands=meter.Analyze(pos);
          if(index<0)continue;
          csv.WriteLine(FormattableString.Invariant($"{index},{pos},{word},{needles.X:F6},{needles.Y:F6}"));
          timeline[0][index]=frame;
          timeline[1][index]=frame with{Meter=Vector3.UnitX,Bands=bands};
          timeline[2][index]=frame with{Meter=new Vector3(2,needles.X,needles.Y)};
       }
    } finally { Require(unda22_destroy(ref e)); }
    var p=Process.Start(new ProcessStartInfo("ffmpeg",$"-v error -y -f f32le -ar 96000 -ac 2 -i \"{folder}/master.f32\" -c:a pcm_f32le \"{folder}/audio.wav\""){UseShellExecute=false,CreateNoWindow=true});p.WaitForExit();Require(p.ExitCode);Console.WriteLine($"WAV ready at {DateTime.Now}");
 }
 const BindingFlags Flags=BindingFlags.NonPublic|BindingFlags.Static;
 static void Main(string[] args){
    folder=Path.GetFullPath(args[0]);
    Generate();
    using var device=(ID3D11Device)typeof(BlueHour).GetMethod("OpenDevice",Flags).Invoke(null,new object[]{DriverType.Hardware});
    using var context=device.ImmediateContext;
    var description=new Texture2DDescription{ArraySize=1,Width=W,Height=H,Format=Format.B8G8R8A8_UNorm,BindFlags=BindFlags.RenderTarget,SampleDescription=new SampleDescription(1,0),MipLevels=1};
    using var image=device.CreateTexture2D(description);
    description.BindFlags=BindFlags.None;description.Usage=ResourceUsage.Staging;description.CPUAccessFlags=CpuAccessFlags.Read;
    using var staging=device.CreateTexture2D(description);
    var pixels=new byte[W*H*4]; var watch=Stopwatch.StartNew();
    var names=new[]{"eclipse","spectrum","vu"};
    Action<Action<SceneFrame>> render = draw => {
       for(int pass=0;pass<3;pass++){
          string name=names[pass];
          if(args.Length>1 && !args[1].Contains(name)) continue;
          Console.WriteLine($"Starting {name} {DateTime.Now}");
          var cmd=$"-nostdin -v error -y -f rawvideo -video_size {W}x{H} -pix_fmt bgra -framerate {fps} -i pipe:0 -an -vf scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p -c:v libx264 -preset veryfast -threads 6 -crf 11 -g 1 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart \"{folder}/{name}-working.mp4\"";
          using var p=Process.Start(new ProcessStartInfo("ffmpeg",cmd){UseShellExecute=false,CreateNoWindow=true,RedirectStandardInput=true});
          using(var stdin=p.StandardInput.BaseStream) {
             for(int i=0;i<len*fps;i++){
                draw(timeline[pass][i]); context.CopyResource(staging,image);
                var m=context.Map(staging,0,MapMode.Read,MapFlags.None);
                try{
                   if(m.RowPitch==W*4)Marshal.Copy(m.DataPointer,pixels,0,pixels.Length);
                   else for(int y=0;y<H;y++)Marshal.Copy(m.DataPointer+y*(int)m.RowPitch,pixels,y*W*4,W*4);
                } finally{context.Unmap(staging,0);}
                stdin.Write(pixels);
                if(i%240==0)Console.WriteLine($"{name} {i}/{len*fps} at {watch.Elapsed.TotalSeconds:F2}s");
             }
          }
          p.WaitForExit();Require(p.ExitCode);
          File.Move(folder+"/"+name+"-working.mp4",folder+"/"+name+".mp4",true);
       }
    };
    typeof(BlueHour).GetMethod("WithSurface",Flags).Invoke(null,new object[]{device,context,image,render});
    Console.WriteLine($"Real-time source render complete {DateTime.Now}");
 }
}
