/* Reconstructed LCM for td4310_fhd_dsi_vdo_chuangwei_malata (trace-based port).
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
    p->dsi.vertical_backporch = 4;
    p->dsi.vertical_frontporch = 24;
    p->dsi.vertical_active_line = 1920;
    p->dsi.horizontal_sync_active = 4;
    p->dsi.horizontal_backporch = 100;
    p->dsi.horizontal_frontporch = 100;
    p->dsi.horizontal_active_pixel = 1080;
    p->dsi.PLL_CLOCK = 468;
    p->dsi.customization_esd_check_enable = 1;
    p->dsi.esd_check_enable = 1;
    p->dsi.lcm_esd_check_table[0].cmd = 0xa;
    p->dsi.lcm_esd_check_table[0].count = 1;
    p->dsi.lcm_esd_check_table[0].para_list[0] = 0x1c;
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
    util.set_reset_pin(1);
    panel_pmic_write(0x1a34, 0x9, 0xf, 0x8);
    panel_pmic_write(0x17c0, 0x1, 0x1, 0x0);
    panel_pmic_write(0x17cc, 0x1, 0x1, 0x0);
    panel_rt5081_update(0xb2, 0xc0, 0xc0);
    panel_rt5081_update(0xb3, 0x1c, 0x3f);
    panel_rt5081_update(0xb4, 0x1c, 0x3f);
    panel_rt5081_update(0xb1, 0x40, 0x40);
    util.mdelay(10);
    panel_rt5081_update(0xb1, 0x8, 0x8);
    util.mdelay(20);
    {
        unsigned char data[] = { 0x00 };
        util.dsi_set_cmdq_V2(0x11, 1, data, 1);
    }
    util.mdelay(150);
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
    util.mdelay(120);
    util.set_reset_pin(0);
    util.mdelay(5);
    panel_rt5081_update(0xb1, 0x0, 0x8);
    util.mdelay(10);
    panel_rt5081_update(0xb1, 0x0, 0x40);
    util.mdelay(5);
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
    util.set_reset_pin(1);
    util.mdelay(20);
    {
        unsigned int q[] = { 0x00023700 };
        util.dsi_set_cmdq(q, 1, 1);
    }
    util.dsi_dcs_read_lcm_reg_v2(0xbf, id, sizeof(id));
    return (id[0] & 0xff) == 0x02 && (id[1] & 0xff) == 0x3c;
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

LCM_DRIVER td4310_fhd_dsi_vdo_chuangwei_malata_lcm_drv = {
    .name = "td4310_fhd_dsi_vdo_chuangwei_malata",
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
