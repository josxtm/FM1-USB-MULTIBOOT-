/* SPDX-License-Identifier: GPL-3.0-only
 * SCREEN BRIDGE-01. Host-only extension of the unmodified Felucca browser engine.
 * Upstream: Leo Kuroshita (@kurogedelic), Hügelton Instruments, v1.8.4.
 */
#ifndef __EMSCRIPTEN__
#error "This bridge is only for the browser WASM build"
#endif
#include "web/emu/felucca_web.c"
#include "bridge-editor.h"

_Static_assert(FELUCCA_WEB && !FELUCCA_OTA && NTRK == 4 && NSTEP == 64 &&
               NENGINES == 14 && P_COUNT == 114 && P_E0 == 106 && G_COUNT == 27,
               "Unexpected FL profile");

/* Match the reference probe. web_render advances the emulated clock only.
 * No audio buffers or input functions are exported by the final module. */
EXPORT void bridge_init(void)
{
    web_nor_erase();
    web_master(700);
    web_boot();
    for (unsigned i = 0; i < 1024; ++i)
        web_render(128);
}

/* DUMP order. No caller-supplied pointers, parameter IDs or commands. */
static int16_t staged[P_COUNT + G_COUNT];
EXPORT int16_t *bridge_stage(void) { return staged; }

EXPORT int bridge_identity(uint32_t engine, uint32_t preset)
{
    return eng_ok(engine) && preset < ENGINES[engine]->npresets &&
           preset_orig(ENGINES[engine], preset) == preset;
}

/* Inert slots, actions and G_ENGSEL (SET special case) are never written.
 * Only accept them if already identical. DUMP.engine identifies the engine. */
static int writable_global(uint32_t id)
{
    return id <= G_CDEPTH || id == G_ROUTE || id == G_SLOT || id == G_RTYPE;
}

EXPORT int bridge_apply(uint32_t selected, uint32_t engine, uint32_t preset)
{
    if (!web_booted || web_boot_ms || selected >= NTRK || !bridge_identity(engine, preset))
        return -1;

    /* Validate the entire candidate against the requested engine before mutation.
     * Reject instead of silently clamping, substituting an alias or loading a bank. */
    for (uint32_t i = 0; i < P_COUNT + G_COUNT; ++i) {
        const param_desc_t *d = i < P_COUNT ? param_desc_of(engine, i) : &GP[i - P_COUNT];
        int16_t v = staged[i];
        if (v < d->min || v > d->max || enum_skip(d, v) ||
            (i >= P_COUNT && !writable_global(i - P_COUNT) && v != *ed_val(i)))
            return (int)i + 1;
    }

    track_select(selected);
    if (engine != ed_eng(TSEL))
        set_engine(engine);
    TSEL->preset = (uint8_t)preset; /* identity only: do not load a patch over edited values */
    for (uint32_t i = 0; i < P_COUNT + G_COUNT; ++i) {
        int16_t *slot;
        const param_desc_t *d = ed_desc(i >= P_COUNT, i < P_COUNT ? i : i - P_COUNT, &slot);
        if (d->max > d->min && (i < P_COUNT || writable_global(i - P_COUNT)))
            *slot = staged[i];
    }
    ui.force = 1;
    for (unsigned i = 0; i < 64; ++i)
        web_render(128);
    return 0;
}

/* Read the actual engine after its fade and redraw. Never echo the staging area. */
EXPORT int16_t *bridge_read(void)
{
    static int16_t actual[3 + P_COUNT + G_COUNT];
    actual[0] = song.sel;
    actual[1] = TSEL->engine;
    actual[2] = TSEL->preset;
    for (uint32_t i = 0; i < P_COUNT + G_COUNT; ++i)
        actual[3 + i] = i < P_COUNT ? motion_base_value(TSEL, i) : *ed_val(i);
    return actual;
}
