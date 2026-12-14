// Local adapter for the pinned Acid-303 voice. Not a standalone synthesizer.
#include "voice.h"
#include <cmath>
#include <cstdint>
#include <iostream>
#include <limits>
#include <string>
#include <vector>

struct Segment { int count, note, gate, accent, slide, trigger; };
int main() {
    static_assert(sizeof(float) == 4 && std::numeric_limits<float>::is_iec559, "float32 required");
    const uint16_t endian = 1;
    if (*reinterpret_cast<const unsigned char*>(&endian) != 1) return 2;
    std::string magic; int rate, n;
    if (!(std::cin >> magic >> rate >> n) || magic != "TD3MO1" || (rate != 44100 && rate != 48000 && rate != 96000) || n < 1 || n > 4096) return 2;
    double a[20];
    for (double &x : a) if (!(std::cin >> x) || !std::isfinite(x)) return 2;
    for (int i=0;i<20;++i) {
        double hi = (i>=15 && i<=17) ? 2 : 1;
        if (a[i]<0 || a[i]>hi || ((i==6 || i==7 || (i>=15 && i<=18)) && std::floor(a[i])!=a[i])) return 2;
    }
    tb303::Controls c;
    c.cutoff=a[0]; c.resonance=a[1]; c.envMod=a[2]; c.decay=a[3]; c.accent=a[4]; c.volume=a[5];
    c.square=a[6]; c.devilFish=a[7]; c.overdrive=a[8]; c.slideTime=a[9]; c.softAttack=a[10];
    c.normalDecay=a[11]; c.accentDecay=a[12]; c.filterTracking=a[13]; c.filterFM=a[14];
    c.accentSweep=a[15]; c.sweepSpeed=a[16]; c.muffler=a[17]; c.waveOff=a[18]; c.subOsc=a[19];
    std::vector<Segment> rows(n); int64_t total=0;
    for (auto &s: rows) {
        if (!(std::cin>>s.count>>s.note>>s.gate>>s.accent>>s.slide>>s.trigger) || s.count<1 || s.note<0 || s.note>127) return 2;
        for (int flag: {s.gate,s.accent,s.slide,s.trigger}) if (flag!=0 && flag!=1) return 2;
        if (!s.gate && (s.accent || s.slide || s.trigger)) return 2;
        total+=s.count; if (total>int64_t(rate)*120) return 2;
    }
    std::string extra; if (std::cin>>extra) return 2;
    tb303::Voice voice; voice.prepare(rate); voice.setControls(c);
    unsigned triggers=0; std::vector<float> output(static_cast<size_t>(total)); size_t offset=0;
    for (const auto &s: rows) {
        tb303::CpuLines l; l.note=s.note; l.gate=s.gate; l.accent=s.accent; l.slide=s.slide;
        if (s.trigger) ++triggers;
        voice.setLines(l,triggers); voice.render(output.data()+offset,s.count); offset+=s.count;
    }
    for (float v: output) if (!std::isfinite(v)) return 3;
    std::cout.write(reinterpret_cast<const char*>(output.data()), output.size()*sizeof(float));
    return std::cout ? 0 : 4;
}
