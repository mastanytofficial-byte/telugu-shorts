// Orthographic sphere renderer. Source maps are north-up 2048x1024 equirectangular RGB.
// Use a clipped tile for close passes, so the camera can approach the cloud tops.
#include <algorithm>
#include <cmath>
#include <cstdint>

namespace {
using Pixel = uint8_t;
constexpr float pi = 3.14159265359f;
inline Pixel byte(float f) { return static_cast<Pixel>(std::clamp(f, 0.f, 255.f)); }
}

extern "C" void shade(Pixel* out, const Pixel* map, int w, int h, float cx, float cy,
                      float r, float yaw, float roll, float phase, int kind) {
    const float cr = cosf(roll), sr = sinf(roll);
    const float sx = -sinf(phase)*.974f, sz = cosf(phase)*.974f;
    const int rim[][3]={{94,158,255},{255,166,80},{249,184,128},{123,199,255}};
    for(int j=0; j<h; ++j) {
        float y = (j+.5f-cy)/r;
        for(int i=0; i<w; ++i) {
            auto dst=out+(j*w+i)*4;
            float x=(i+.5f-cx)/r;
            float q=x*x+y*y;
            if(q>1.46f) continue;
            // Fine aureole softens the terminator at the lit limb.
            float bright=std::max(0.f,x*sx-y*.225f);
            if(q>=1.f){
                const float altitude=(q-1.f)*std::max(1.f,r/730.f);
                float halo=expf(-13.f*altitude)*.32f+expf(-90.f*altitude)*.55f;
                for(int k=0;k<3;k++) dst[k]=rim[kind][k];
                dst[3]=byte(255.f*halo*(.14f+bright));
                continue;
            }
            float z=sqrtf(1-q);
            float light=std::max(0.f,x*sx-y*.225f+z*sz);
            float u=(.5f+(atan2f(x*cr+y*sr,z)+yaw)/(2*pi))*2048.f;
            float v=std::clamp((.5f+asinf(std::clamp(y*cr-x*sr,-1.f,1.f))/pi)*1024.f,0.f,1022.99f);
            int a=static_cast<int>(floorf(u)), b=static_cast<int>(v);
            float h1=u-a, h2=v-b;
            int off=(b*2048+(a&2047))*3, next=(b*2048+((a+1)&2047))*3;
            float lum=.04f+1.02f*sqrtf(light);
            float edge=1.f-z;
            float haze=(.09f+light)*edge*edge*(kind==0?1.05f:.52f);
            float glint=(kind==0?.40f:.21f)*expf(-16.f*z)*(.2f+bright);
            for(int k=0;k<3;k++){
                auto tex=map+k;
                float p=tex[off]*(1-h1)+tex[next]*h1;
                float s=tex[off+6144]*(1-h1)+tex[next+6144]*h1;
                float albedo=p+h2*(s-p);
                float val=albedo*lum + (haze+glint)*rim[kind][k] + (k==2?10.f:4.f);
                if(kind>=2 && val>184.f) val=184.f+68.f*(1.f-expf((184.f-val)/68.f));
                dst[k]=byte(val);
            }
            dst[3]=byte(255.f*std::min(1.f,.5f+(1-q)*r*.5f));
        }
    }
}
