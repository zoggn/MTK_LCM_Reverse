/* Reconstructed LCM for otm1287a_hd720_dsi_vdo_factory (trace-based port).
 * Review board power, control flow and ESD settings before integration.
 * Image SHA-256 3ef1d70022ff1afc3aff0b2ccf8df2ac4a7bbdfa53a7b838f3e3951c9e1e695a */
#include "lcm_drv.h"
#ifdef BUILD_LK
#include <string.h>
#else
#include <linux/string.h>
#endif

static LCM_UTIL_FUNCS util;

static void set_util_funcs(const LCM_UTIL_FUNCS *f)
{
    util = *f;
}

static void get_params(LCM_PARAMS *p)
{
    memset(p, 0, sizeof(*p));
    p->type = 2;
    p->width = 720;
    p->height = 1280;
    p->dsi.mode = 3;
    p->dsi.LANE_NUM = 4;
    p->dsi.data_format.format = 2;
    p->dsi.PS = 2;
    p->dsi.packet_size = 256;
    p->dsi.vertical_sync_active = 8;
    p->dsi.vertical_backporch = 14;
    p->dsi.vertical_frontporch = 16;
    p->dsi.vertical_active_line = 1280;
    p->dsi.horizontal_sync_active = 8;
    p->dsi.horizontal_backporch = 74;
    p->dsi.horizontal_frontporch = 74;
    p->dsi.horizontal_active_pixel = 720;
    p->dsi.PLL_CLOCK = 218;
    p->dsi.customization_esd_check_enable = 0;
    p->dsi.esd_check_enable = 0;
    /* TODO: unmapped source byte 0x22c = 0x1. */
}

static void init(void)
{
    util.set_reset_pin(1);
    util.mdelay(10);
    util.set_reset_pin(0);
    util.mdelay(20);
    util.set_reset_pin(1);
    util.mdelay(100);
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x12, 0x87, 0x01 };
        util.dsi_set_cmdq_V2(0xff, 3, data, 1);
    }
    {
        unsigned char data[] = { 0x80 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x12, 0x87 };
        util.dsi_set_cmdq_V2(0xff, 2, data, 1);
    }
    {
        unsigned char data[] = { 0x92 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x30, 0x02 };
        util.dsi_set_cmdq_V2(0xff, 2, data, 1);
    }
    {
        unsigned char data[] = { 0x80 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x64, 0x00, 0x10, 0x10, 0x00, 0x64, 0x10, 0x10 };
        util.dsi_set_cmdq_V2(0xc0, 9, data, 1);
    }
    {
        unsigned char data[] = { 0x90 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x5c, 0x00, 0x01, 0x00, 0x04 };
        util.dsi_set_cmdq_V2(0xc0, 6, data, 1);
    }
    {
        unsigned char data[] = { 0xb3 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x55 };
        util.dsi_set_cmdq_V2(0xc0, 2, data, 1);
    }
    {
        unsigned char data[] = { 0x81 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x55 };
        util.dsi_set_cmdq_V2(0xc1, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xa0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x02 };
        util.dsi_set_cmdq_V2(0xc1, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xa0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x05, 0x10, 0x04, 0x02, 0x05, 0x15, 0x11, 0x05, 0x10, 0x07, 0x02, 0x05, 0x15, 0x11 };
        util.dsi_set_cmdq_V2(0xc4, 14, data, 1);
    }
    {
        unsigned char data[] = { 0xb0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xc4, 2, data, 1);
    }
    {
        unsigned char data[] = { 0x91 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x46, 0x42 };
        util.dsi_set_cmdq_V2(0xc5, 2, data, 1);
    }
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xc7, 0xc7 };
        util.dsi_set_cmdq_V2(0xd8, 2, data, 1);
    }
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x7d };
        util.dsi_set_cmdq_V2(0xd9, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xb3 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x44 };
        util.dsi_set_cmdq_V2(0xc5, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xbb };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x8a };
        util.dsi_set_cmdq_V2(0xc5, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x82 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0a };
        util.dsi_set_cmdq_V2(0xc4, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xc6 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x03 };
        util.dsi_set_cmdq_V2(0xb0, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xb2 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xf5, 2, data, 1);
    }
    {
        unsigned char data[] = { 0xb6 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xf5, 2, data, 1);
    }
    {
        unsigned char data[] = { 0x94 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xf5, 2, data, 1);
    }
    {
        unsigned char data[] = { 0xd2 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x06, 0x15 };
        util.dsi_set_cmdq_V2(0xf5, 2, data, 1);
    }
    {
        unsigned char data[] = { 0xb4 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xcc };
        util.dsi_set_cmdq_V2(0xc5, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x90 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x02, 0x11, 0x02, 0x11 };
        util.dsi_set_cmdq_V2(0xf5, 4, data, 1);
    }
    {
        unsigned char data[] = { 0x90 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x50 };
        util.dsi_set_cmdq_V2(0xc5, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x94 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x66 };
        util.dsi_set_cmdq_V2(0xc5, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x80 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xcb, 11, data, 1);
    }
    {
        unsigned char data[] = { 0x90 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xcb, 15, data, 1);
    }
    {
        unsigned char data[] = { 0xa0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xcb, 15, data, 1);
    }
    {
        unsigned char data[] = { 0xb0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xcb, 15, data, 1);
    }
    {
        unsigned char data[] = { 0xc0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x05, 0x05, 0x05, 0x05, 0x05, 0x05, 0x05, 0x05, 0x05, 0x00, 0x05, 0x05, 0x00, 0x05, 0x05 };
        util.dsi_set_cmdq_V2(0xcb, 15, data, 1);
    }
    {
        unsigned char data[] = { 0xd0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x05, 0x05, 0x05, 0x05, 0x05, 0x05, 0x05, 0x05 };
        util.dsi_set_cmdq_V2(0xcb, 15, data, 1);
    }
    {
        unsigned char data[] = { 0xe0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x05, 0x00, 0x05, 0x05, 0x00, 0x05, 0x05, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xcb, 14, data, 1);
    }
    {
        unsigned char data[] = { 0xf0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xff, 0xff, 0xff, 0xff, 0xff, 0xff, 0xff, 0xff, 0xff, 0xff, 0xff };
        util.dsi_set_cmdq_V2(0xcb, 11, data, 1);
    }
    {
        unsigned char data[] = { 0x80 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x2e, 0x2d, 0x29, 0x2a, 0x0e, 0x10, 0x0a, 0x0c, 0x02, 0x00, 0x04, 0x00, 0x00, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xcc, 15, data, 1);
    }
    {
        unsigned char data[] = { 0x90 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x2e, 0x2d, 0x29, 0x2a, 0x0d, 0x0f, 0x09, 0x0b };
        util.dsi_set_cmdq_V2(0xcc, 15, data, 1);
    }
    {
        unsigned char data[] = { 0xa0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x01, 0x00, 0x03, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xcc, 14, data, 1);
    }
    {
        unsigned char data[] = { 0xb0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x2d, 0x2e, 0x29, 0x2a, 0x0b, 0x09, 0x0f, 0x0d, 0x03, 0x00, 0x01, 0x00, 0x00, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xcc, 15, data, 1);
    }
    {
        unsigned char data[] = { 0xc0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x2d, 0x2e, 0x29, 0x2a, 0x0c, 0x0a, 0x10, 0x0e };
        util.dsi_set_cmdq_V2(0xcc, 15, data, 1);
    }
    {
        unsigned char data[] = { 0xd0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x04, 0x00, 0x02, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xcc, 14, data, 1);
    }
    {
        unsigned char data[] = { 0x80 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x8b, 0x03, 0x00, 0x8a, 0x03, 0x00, 0x89, 0x03, 0x00, 0x88, 0x03, 0x00 };
        util.dsi_set_cmdq_V2(0xce, 12, data, 1);
    }
    {
        unsigned char data[] = { 0x90 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xce, 14, data, 1);
    }
    {
        unsigned char data[] = { 0xa0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x38, 0x07, 0x04, 0xfb, 0x00, 0x00, 0x00, 0x38, 0x06, 0x04, 0xfc, 0x00, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xce, 14, data, 1);
    }
    {
        unsigned char data[] = { 0xb0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x38, 0x05, 0x04, 0xfd, 0x00, 0x00, 0x00, 0x38, 0x04, 0x04, 0xfe, 0x00, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xce, 14, data, 1);
    }
    {
        unsigned char data[] = { 0xc0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x38, 0x03, 0x04, 0xff, 0x00, 0x00, 0x00, 0x38, 0x02, 0x05, 0x00, 0x00, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xce, 14, data, 1);
    }
    {
        unsigned char data[] = { 0xd0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x38, 0x01, 0x05, 0x01, 0x00, 0x00, 0x00, 0x38, 0x00, 0x05, 0x02, 0x00, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xce, 14, data, 1);
    }
    {
        unsigned char data[] = { 0x80 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xcf, 14, data, 1);
    }
    {
        unsigned char data[] = { 0x90 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xcf, 14, data, 1);
    }
    {
        unsigned char data[] = { 0xa0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xcf, 14, data, 1);
    }
    {
        unsigned char data[] = { 0xb0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xcf, 14, data, 1);
    }
    {
        unsigned char data[] = { 0xc0 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x01, 0x01, 0x20, 0x20, 0x00, 0x00, 0x01, 0x82, 0x10, 0x00, 0x00 };
        util.dsi_set_cmdq_V2(0xcf, 11, data, 1);
    }
    {
        unsigned char data[] = { 0xb5 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00, 0x6f, 0xff, 0x00, 0x6f, 0xff };
        util.dsi_set_cmdq_V2(0xc5, 6, data, 1);
    }
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x05, 0x0e, 0x17, 0x20, 0x2d, 0x39, 0x3a, 0x65, 0x58, 0x74, 0x8c, 0x73, 0x80, 0x56, 0x4d, 0x3e, 0x2c, 0x1f, 0x1a, 0x10 };
        util.dsi_set_cmdq_V2(0xe1, 20, data, 1);
    }
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x05, 0x0f, 0x17, 0x20, 0x2d, 0x39, 0x3a, 0x65, 0x58, 0x74, 0x8c, 0x73, 0x80, 0x56, 0x4d, 0x3e, 0x2c, 0x1f, 0x1a, 0x10 };
        util.dsi_set_cmdq_V2(0xe2, 20, data, 1);
    }
    {
        unsigned char data[] = { 0xb2 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x81 };
        util.dsi_set_cmdq_V2(0xc4, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xb5 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x80 };
        util.dsi_set_cmdq_V2(0xc4, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x93 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xb0 };
        util.dsi_set_cmdq_V2(0xc1, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xff, 0xff, 0xff };
        util.dsi_set_cmdq_V2(0xff, 3, data, 1);
    }
    {
        unsigned char data[] = { 0x92 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x02 };
        util.dsi_set_cmdq_V2(0xb3, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x80 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x01 };
        util.dsi_set_cmdq_V2(0xc4, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x11, 1, data, 1);
    }
    util.mdelay(120);
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x29, 1, data, 1);
    }
    util.mdelay(10);
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x11, 1, data, 1);
    }
    util.mdelay(120);
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x29, 1, data, 1);
    }
    util.mdelay(10);
}

static void suspend(void)
{
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x28, 1, data, 1);
    }
    util.mdelay(10);
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x10, 1, data, 1);
    }
    util.mdelay(120);
    util.set_reset_pin(1);
    util.mdelay(20);
    util.set_reset_pin(0);
    util.mdelay(20);
    util.set_reset_pin(1);
    util.mdelay(100);
}

static void resume(void)
{
    init();
}

static unsigned int compare_id(void)
{
    unsigned char id[2] = {0};
    util.set_reset_pin(1);
    util.mdelay(10);
    util.set_reset_pin(0);
    util.mdelay(20);
    util.set_reset_pin(1);
    util.mdelay(100);
    {
        unsigned int q[] = { 0x00023700 };
        util.dsi_set_cmdq(q, 1, 1);
    }
    util.mdelay(20);
    util.dsi_dcs_read_lcm_reg_v2(0xa1, id, sizeof(id));
    return (id[1] & 0xff) == 0x8b;
}

LCM_DRIVER otm1287a_hd720_dsi_vdo_factory_lcm_drv = {
    .name = "otm1287a_hd720_dsi_vdo_factory",
    .set_util_funcs = set_util_funcs,
    .get_params = get_params,
    .init = init,
    .suspend = suspend,
    .resume = resume,
    .compare_id = compare_id,
};
