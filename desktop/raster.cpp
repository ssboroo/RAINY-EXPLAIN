// Flat-shaded triangle rasterizer. Camera faces +Z. Input is a contiguous
// float32 array of camera-space triangle vertices followed by RGB per face.
#include <algorithm>
#include <cmath>
#include <vector>
#ifdef _WIN32
#define EXPORT __declspec(dllexport)
#else
#define EXPORT
#endif
extern "C" EXPORT int paint(unsigned char* pixels, int width, int height,
                            const float* faces, int count, float focal) {
    if (width<1 || height<1 || width>4096 || height>4096 || count<0 || count>500000)
        return 0;
    std::vector<float> depth(width*height,0);
    for(int n=0; n<count; n++, faces+=12) {
        float x[3],y[3],z[3];
        bool visible=true;
        for(int k=0;k<3;k++) {
            if(!(faces[3*k+2]>.08f)) {visible=false;break;}
            z[k]=1/faces[3*k+2];
            x[k]=width*.5f+focal*faces[3*k]*z[k];
            y[k]=height*.45f-focal*faces[3*k+1]*z[k];
        }
        if(!visible) continue;
        const int left=int(std::max(0.f,std::min({x[0],x[1],x[2]})));
        const int right=int(std::min(float(width-1),std::max({x[0],x[1],x[2]})));
        const int top=int(std::max(0.f,std::min({y[0],y[1],y[2]})));
        const int bottom=int(std::min(float(height-1),std::max({y[0],y[1],y[2]})));
        float ax=x[1]-x[0],ay=y[1]-y[0],bx=x[2]-x[0],by=y[2]-y[0];
        float det=ax*by-ay*bx;
        if(std::abs(det)<.001f)continue;
        for(int j=top;j<=bottom;j++) for(int i=left;i<=right;i++) {
            float dx=i+.5f-x[0],dy=j+.5f-y[0];
            float a=(dx*by-dy*bx)/det,b=(dy*ax-dx*ay)/det;
            if(a<-.00001f || b<-.00001f || a+b>1.00001f)continue;
            float iz=z[0]+a*(z[1]-z[0])+b*(z[2]-z[0]);
            const int idx=j*width+i;
            if(iz<=depth[idx])continue;
            depth[idx]=iz;
            for(int c=0;c<3;c++)pixels[3*idx+c]=(unsigned char)faces[9+c];
        }
    }
    return 1;
}
