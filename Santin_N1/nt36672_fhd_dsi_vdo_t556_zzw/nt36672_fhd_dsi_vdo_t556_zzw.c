/* Reconstructed LCM for nt36672_fhd_dsi_vdo_t556_zzw (trace-based port).
 * Review board power, control flow and ESD settings before integration.
 * Image SHA-256 3ef1d70022ff1afc3aff0b2ccf8df2ac4a7bbdfa53a7b838f3e3951c9e1e695a */
#include "lcm_drv.h"
#ifdef BUILD_LK
#include <string.h>
#else
#include <linux/string.h>
#endif
#include "panel_board.h"

static LCM_UTIL_FUNCS util;

static void set_util_funcs(const LCM_UTIL_FUNCS *f)
{
    util = *f;
}

static void get_params(LCM_PARAMS *p)
{
    memset(p, 0, sizeof(*p));
    p->type = 2;
    p->lcm_if = 1;
    p->width = 1080;
    p->height = 1920;
    p->dsi.mode = 2;
    p->dsi.LANE_NUM = 4;
    p->dsi.data_format.format = 2;
    p->dsi.PS = 2;
    p->dsi.packet_size = 256;
    p->dsi.vertical_sync_active = 2;
    p->dsi.vertical_backporch = 8;
    p->dsi.vertical_frontporch = 6;
    p->dsi.vertical_active_line = 1920;
    p->dsi.horizontal_sync_active = 6;
    p->dsi.horizontal_backporch = 70;
    p->dsi.horizontal_frontporch = 60;
    p->dsi.horizontal_active_pixel = 1080;
    p->dsi.PLL_CLOCK = 416;
    p->dsi.customization_esd_check_enable = 1;
    p->dsi.esd_check_enable = 1;
    p->dsi.lcm_esd_check_table[0].cmd = 0xa;
    p->dsi.lcm_esd_check_table[0].count = 1;
    p->dsi.lcm_esd_check_table[0].para_list[0] = 0x9c;
}

static void init_power(void)
{
    /* No observed utility calls. Check direct platform calls separately. */
}

static void suspend_power(void)
{
    /* No observed utility calls. Check direct platform calls separately. */
}

static void resume_power(void)
{
    /* No observed utility calls. Check direct platform calls separately. */
}

static void init(void)
{
    util.set_reset_pin(0);
    panel_pmic_write(0x1a34, 0x9, 0xf, 0x8);
    panel_pmic_write(0x17c0, 0x1, 0x1, 0x0);
    panel_pmic_write(0x17cc, 0x1, 0x1, 0x0);
    panel_rt5081_update(0xb2, 0xc0, 0xc0);
    panel_rt5081_update(0xb3, 0x1c, 0x3f);
    panel_rt5081_update(0xb4, 0x1c, 0x3f);
    panel_rt5081_update(0xb1, 0x48, 0x48);
    util.mdelay(12);
    util.set_reset_pin(1);
    util.mdelay(12);
    util.set_reset_pin(0);
    util.mdelay(7);
    util.set_reset_pin(1);
    util.mdelay(12);
    {
        unsigned char data[] = { 0x20 };
        util.dsi_set_cmdq_V2(0xff, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x01 };
        util.dsi_set_cmdq_V2(0xfb, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x33 };
        util.dsi_set_cmdq_V2(0x01, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x99 };
        util.dsi_set_cmdq_V2(0x06, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x9e };
        util.dsi_set_cmdq_V2(0x07, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x30 };
        util.dsi_set_cmdq_V2(0x0e, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x2e };
        util.dsi_set_cmdq_V2(0x0f, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x33 };
        util.dsi_set_cmdq_V2(0x1d, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x44 };
        util.dsi_set_cmdq_V2(0x6d, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x03 };
        util.dsi_set_cmdq_V2(0x68, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x99 };
        util.dsi_set_cmdq_V2(0x69, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0f };
        util.dsi_set_cmdq_V2(0x89, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xcd };
        util.dsi_set_cmdq_V2(0x95, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xcd };
        util.dsi_set_cmdq_V2(0x96, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x24 };
        util.dsi_set_cmdq_V2(0xff, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x01 };
        util.dsi_set_cmdq_V2(0xfb, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x01 };
        util.dsi_set_cmdq_V2(0x00, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x1c };
        util.dsi_set_cmdq_V2(0x01, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0b };
        util.dsi_set_cmdq_V2(0x02, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0c };
        util.dsi_set_cmdq_V2(0x03, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x29 };
        util.dsi_set_cmdq_V2(0x04, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0f };
        util.dsi_set_cmdq_V2(0x05, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0f };
        util.dsi_set_cmdq_V2(0x06, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x03 };
        util.dsi_set_cmdq_V2(0x07, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x05 };
        util.dsi_set_cmdq_V2(0x08, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x22 };
        util.dsi_set_cmdq_V2(0x09, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x0a, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x24 };
        util.dsi_set_cmdq_V2(0x0b, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x13 };
        util.dsi_set_cmdq_V2(0x0c, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x13 };
        util.dsi_set_cmdq_V2(0x0d, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x15 };
        util.dsi_set_cmdq_V2(0x0e, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x15 };
        util.dsi_set_cmdq_V2(0x0f, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x17 };
        util.dsi_set_cmdq_V2(0x10, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x17 };
        util.dsi_set_cmdq_V2(0x11, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x01 };
        util.dsi_set_cmdq_V2(0x12, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x1c };
        util.dsi_set_cmdq_V2(0x13, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0b };
        util.dsi_set_cmdq_V2(0x14, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0c };
        util.dsi_set_cmdq_V2(0x15, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x29 };
        util.dsi_set_cmdq_V2(0x16, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0f };
        util.dsi_set_cmdq_V2(0x17, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0f };
        util.dsi_set_cmdq_V2(0x18, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x04 };
        util.dsi_set_cmdq_V2(0x19, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x06 };
        util.dsi_set_cmdq_V2(0x1a, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x23 };
        util.dsi_set_cmdq_V2(0x1b, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0f };
        util.dsi_set_cmdq_V2(0x1c, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x24 };
        util.dsi_set_cmdq_V2(0x1d, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x13 };
        util.dsi_set_cmdq_V2(0x1e, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x13 };
        util.dsi_set_cmdq_V2(0x1f, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x15 };
        util.dsi_set_cmdq_V2(0x20, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x15 };
        util.dsi_set_cmdq_V2(0x21, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x17 };
        util.dsi_set_cmdq_V2(0x22, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x17 };
        util.dsi_set_cmdq_V2(0x23, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x04 };
        util.dsi_set_cmdq_V2(0x2f, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x08 };
        util.dsi_set_cmdq_V2(0x30, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x04 };
        util.dsi_set_cmdq_V2(0x31, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x08 };
        util.dsi_set_cmdq_V2(0x32, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x04 };
        util.dsi_set_cmdq_V2(0x33, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x04 };
        util.dsi_set_cmdq_V2(0x34, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x35, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x09 };
        util.dsi_set_cmdq_V2(0x37, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x80 };
        util.dsi_set_cmdq_V2(0x38, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x80 };
        util.dsi_set_cmdq_V2(0x39, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xc0 };
        util.dsi_set_cmdq_V2(0x3b, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x80 };
        util.dsi_set_cmdq_V2(0x3f, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x82 };
        util.dsi_set_cmdq_V2(0x68, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x78, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x23 };
        util.dsi_set_cmdq_V2(0x79, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x12 };
        util.dsi_set_cmdq_V2(0x7a, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x9b };
        util.dsi_set_cmdq_V2(0x7b, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x80 };
        util.dsi_set_cmdq_V2(0x7c, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x09 };
        util.dsi_set_cmdq_V2(0x7d, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x02 };
        util.dsi_set_cmdq_V2(0x7e, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xf0 };
        util.dsi_set_cmdq_V2(0x8e, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x81 };
        util.dsi_set_cmdq_V2(0x92, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0a };
        util.dsi_set_cmdq_V2(0x93, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0a };
        util.dsi_set_cmdq_V2(0x94, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x33 };
        util.dsi_set_cmdq_V2(0x99, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xff };
        util.dsi_set_cmdq_V2(0x9b, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x9f, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x91 };
        util.dsi_set_cmdq_V2(0xa3, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0xb3, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0xb4, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x04 };
        util.dsi_set_cmdq_V2(0xb5, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x40 };
        util.dsi_set_cmdq_V2(0xdc, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x03 };
        util.dsi_set_cmdq_V2(0xdd, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x01 };
        util.dsi_set_cmdq_V2(0xde, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x3d };
        util.dsi_set_cmdq_V2(0xdf, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x3d };
        util.dsi_set_cmdq_V2(0xe0, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x22 };
        util.dsi_set_cmdq_V2(0xe1, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x24 };
        util.dsi_set_cmdq_V2(0xe2, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0a };
        util.dsi_set_cmdq_V2(0xe3, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0a };
        util.dsi_set_cmdq_V2(0xe4, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x01 };
        util.dsi_set_cmdq_V2(0xe8, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x12 };
        util.dsi_set_cmdq_V2(0xe9, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x40 };
        util.dsi_set_cmdq_V2(0xed, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x25 };
        util.dsi_set_cmdq_V2(0xff, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x01 };
        util.dsi_set_cmdq_V2(0xfb, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x82 };
        util.dsi_set_cmdq_V2(0x17, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x1b };
        util.dsi_set_cmdq_V2(0x21, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x1b };
        util.dsi_set_cmdq_V2(0x22, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x81 };
        util.dsi_set_cmdq_V2(0x24, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x81 };
        util.dsi_set_cmdq_V2(0x25, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x2a };
        util.dsi_set_cmdq_V2(0x30, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x2a };
        util.dsi_set_cmdq_V2(0x31, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x32 };
        util.dsi_set_cmdq_V2(0x32, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x64 };
        util.dsi_set_cmdq_V2(0x33, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x64 };
        util.dsi_set_cmdq_V2(0x34, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x32 };
        util.dsi_set_cmdq_V2(0x35, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xcd };
        util.dsi_set_cmdq_V2(0x36, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xcd };
        util.dsi_set_cmdq_V2(0x37, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x2a };
        util.dsi_set_cmdq_V2(0x38, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x11 };
        util.dsi_set_cmdq_V2(0x3f, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x99 };
        util.dsi_set_cmdq_V2(0x40, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x99 };
        util.dsi_set_cmdq_V2(0x41, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x33 };
        util.dsi_set_cmdq_V2(0x42, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xfa };
        util.dsi_set_cmdq_V2(0x43, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xfa };
        util.dsi_set_cmdq_V2(0x44, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x22 };
        util.dsi_set_cmdq_V2(0x45, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x12 };
        util.dsi_set_cmdq_V2(0x46, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x12 };
        util.dsi_set_cmdq_V2(0x47, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x22 };
        util.dsi_set_cmdq_V2(0x48, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x12 };
        util.dsi_set_cmdq_V2(0x49, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x12 };
        util.dsi_set_cmdq_V2(0x4a, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xb6 };
        util.dsi_set_cmdq_V2(0x4c, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xfa };
        util.dsi_set_cmdq_V2(0x4d, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x10 };
        util.dsi_set_cmdq_V2(0x51, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x50 };
        util.dsi_set_cmdq_V2(0x52, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x50 };
        util.dsi_set_cmdq_V2(0x53, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xcb };
        util.dsi_set_cmdq_V2(0x54, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x33 };
        util.dsi_set_cmdq_V2(0x55, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x22 };
        util.dsi_set_cmdq_V2(0x58, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x05 };
        util.dsi_set_cmdq_V2(0x59, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0a };
        util.dsi_set_cmdq_V2(0x5a, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0a };
        util.dsi_set_cmdq_V2(0x5b, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x25 };
        util.dsi_set_cmdq_V2(0x5c, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x80 };
        util.dsi_set_cmdq_V2(0x5d, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x80 };
        util.dsi_set_cmdq_V2(0x5e, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x28 };
        util.dsi_set_cmdq_V2(0x5f, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x3f };
        util.dsi_set_cmdq_V2(0x62, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x82 };
        util.dsi_set_cmdq_V2(0x63, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x65, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xdd };
        util.dsi_set_cmdq_V2(0x66, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x6d };
        util.dsi_set_cmdq_V2(0x6c, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x6d };
        util.dsi_set_cmdq_V2(0x71, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x25 };
        util.dsi_set_cmdq_V2(0x78, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0xc3, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x26 };
        util.dsi_set_cmdq_V2(0xff, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x01 };
        util.dsi_set_cmdq_V2(0xfb, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xc8 };
        util.dsi_set_cmdq_V2(0x06, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0d };
        util.dsi_set_cmdq_V2(0x19, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x08 };
        util.dsi_set_cmdq_V2(0x1a, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xaf };
        util.dsi_set_cmdq_V2(0x1c, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x0b };
        util.dsi_set_cmdq_V2(0x1d, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xb8 };
        util.dsi_set_cmdq_V2(0x1e, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xaf };
        util.dsi_set_cmdq_V2(0x36, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x1d };
        util.dsi_set_cmdq_V2(0x37, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xfe };
        util.dsi_set_cmdq_V2(0x38, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xaf };
        util.dsi_set_cmdq_V2(0x4f, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xaf };
        util.dsi_set_cmdq_V2(0x68, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x20 };
        util.dsi_set_cmdq_V2(0x99, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x27 };
        util.dsi_set_cmdq_V2(0xff, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x01 };
        util.dsi_set_cmdq_V2(0xfb, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x08 };
        util.dsi_set_cmdq_V2(0x13, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x43 };
        util.dsi_set_cmdq_V2(0x14, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xb8 };
        util.dsi_set_cmdq_V2(0x16, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xb8 };
        util.dsi_set_cmdq_V2(0x17, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x02 };
        util.dsi_set_cmdq_V2(0x7a, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x25 };
        util.dsi_set_cmdq_V2(0xff, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x01 };
        util.dsi_set_cmdq_V2(0xfb, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x01 };
        util.dsi_set_cmdq_V2(0x0c, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x10 };
        util.dsi_set_cmdq_V2(0x0b, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x82 };
        util.dsi_set_cmdq_V2(0x0a, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x10 };
        util.dsi_set_cmdq_V2(0xff, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x01 };
        util.dsi_set_cmdq_V2(0xfb, 1, data, 1);
    }
    {
        unsigned char data[] = { 0xff };
        util.dsi_set_cmdq_V2(0x51, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x24 };
        util.dsi_set_cmdq_V2(0x53, 1, data, 1);
    }
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x55, 1, data, 1);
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
    util.mdelay(20);
}

static void suspend(void)
{
    {
        unsigned char data[] = { 0 };
        util.dsi_set_cmdq_V2(0x28, 0, data, 1);
    }
    util.mdelay(20);
    {
        unsigned char data[] = { 0 };
        util.dsi_set_cmdq_V2(0x10, 0, data, 1);
    }
    util.mdelay(80);
    panel_rt5081_update(0xb1, 0x0, 0x48);
    util.mdelay(5);
    util.set_reset_pin(0);
    util.mdelay(10);
    util.set_reset_pin(1);
}

static void resume(void)
{
    init();
}

static unsigned int compare_id(void)
{
    unsigned char id[2] = {0};
    util.set_reset_pin(0);
    panel_pmic_write(0x1a34, 0x9, 0xf, 0x8);
    panel_pmic_write(0x17c0, 0x1, 0x1, 0x0);
    panel_pmic_write(0x17cc, 0x1, 0x1, 0x0);
    panel_rt5081_update(0xb2, 0xc0, 0xc0);
    panel_rt5081_update(0xb3, 0x1c, 0x3f);
    panel_rt5081_update(0xb4, 0x1c, 0x3f);
    panel_rt5081_update(0xb1, 0x48, 0x48);
    util.mdelay(12);
    util.set_reset_pin(1);
    util.mdelay(12);
    util.set_reset_pin(0);
    util.mdelay(7);
    util.set_reset_pin(1);
    util.mdelay(12);
    {
        unsigned int q[] = { 0x00023700 };
        util.dsi_set_cmdq(q, 1, 1);
    }
    util.dsi_dcs_read_lcm_reg_v2(0xf4, id, sizeof(id));
    return (id[0] & 0xff) == 0x70;
}

static void set_backlight_cmdq(void *handle, unsigned int level)
{
    (void)handle;
    {
        unsigned char data[] = { (unsigned char)level };
        util.dsi_set_cmdq_V2(0x51, 1, data, 1);
    }
}

static void update(unsigned x, unsigned y, unsigned width, unsigned height)
{
    unsigned int x1 = x + width - 1, y1 = y + height - 1;
    unsigned int q[3];
    q[0] = 0x00053902;
    q[1] = 0x2a | (x & 0xff00) | ((x & 255) << 16) | ((x1 >> 8) << 24);
    q[2] = x1 & 255;
    util.dsi_set_cmdq(q, 3, 1);
    q[1] = 0x2b | (y & 0xff00) | ((y & 255) << 16) | ((y1 >> 8) << 24);
    q[2] = y1 & 255;
    util.dsi_set_cmdq(q, 3, 1);
    q[0] = 0x002c3909;
    util.dsi_set_cmdq(q, 1, 0);
}

LCM_DRIVER nt36672_fhd_dsi_vdo_t556_zzw_lcm_drv = {
    .name = "nt36672_fhd_dsi_vdo_t556_zzw",
    .set_util_funcs = set_util_funcs,
    .get_params = get_params,
    .init_power = init_power,
    .suspend_power = suspend_power,
    .resume_power = resume_power,
    .init = init,
    .suspend = suspend,
    .resume = resume,
    .compare_id = compare_id,
    .set_backlight_cmdq = set_backlight_cmdq,
    .update = update,
};
