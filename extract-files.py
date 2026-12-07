#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2024 The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

import sys
from pathlib import Path

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)

# SSOT DVS keep-haptic: device/.../audio/patch_libar_pal_dvs_keep_haptic.py
sys.path.insert(0, str(Path(__file__).resolve().parent / 'audio'))
from patch_libar_pal_dvs_keep_haptic import (  # noqa: E402
    blob_fixup_dvs_keep_haptic,
)

namespace_imports = [
    'hardware/qcom-caf/sm8550',
    'hardware/qcom-caf/wlan',
    'hardware/sony',
    'vendor/qcom/opensource/commonsys/display',
    'vendor/qcom/opensource/commonsys-intf/display',
    'vendor/qcom/opensource/dataservices',
    'vendor/sony/sm8550-common',
]


def lib_fixup_vendor_suffix(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_{partition}' if partition == 'vendor' else None


def blob_fixup_shsusrd_clamp_stat_guards(ctx, file, file_path, *args, **kwargs):
    # Guard thong ke cua QTI abort khi counter tran/am o first-cycle (node tai dung).
    # Thay b.cond -> csel Rx, xzr, Rx, cond (va retarget carry 0x1d988 -> store) de bo mau, tu hoi phuc.
    patches = (
        # shsusr_netdev_ht_update_node (7 site underflow delta)
        (0x28230, 0x54000FA3, 0x9A8833E8),
        (0x28244, 0x54000F03, 0x9A8933E9),
        (0x28258, 0x54000E63, 0x9A8833E8),
        (0x2826C, 0x54000DC3, 0x9A8933E9),
        (0x28280, 0x54000D23, 0x9A8833E8),
        (0x28294, 0x54000C83, 0x9A8933E9),
        (0x282A8, 0x54000BE3, 0x9A8833E8),
        # shsusr_update_ht_node (4 site flow stats)
        (0x1D988, 0x1400008C, 0x14000051),
        (0x1DAEC, 0x54000662, 0x9A8A23EA),
        (0x1DB34, 0x54000463, 0x9A8A33EA),
        (0x1DB4C, 0x54000362, 0x9A8923E9),
        # shsusr_read_netdev + read_top_flows + read_gold_flows (16 site tong/dem/delta)
        (0x20944, 0x54004F22, 0x9A8823E8),
        (0x223B0, 0x5400E103, 0x9A8933E9),
        (0x2313C, 0x54007462, 0x9A8823E8),
        (0x23724, 0x54004563, 0x9A8933E9),
        (0x24A08, 0x5401BBE2, 0x9A9C23FC),
        (0x24A74, 0x5401B882, 0x9A9723F7),
        (0x24A80, 0x5401B822, 0x9A9623F6),
        (0x25DE4, 0x54011D02, 0x9A9523F5),
        (0x25DF0, 0x54011CA2, 0x9A9423F4),
        (0x25DFC, 0x54011C42, 0x9A9823F8),
        (0x25E2C, 0x54009BC3, 0x9A8A33EA),
        (0x25E44, 0x54011A02, 0x9A8823E8),
        (0x27454, 0x54006982, 0x9A8623E6),
        (0x274B4, 0x54006682, 0x9A8823E8),
        (0x278F8, 0x54004462, 0x9A8823E8),
        (0x2792C, 0x540042C2, 0x9A8823E8),
    )
    with open(file_path, 'r+b') as f:
        for off, old_w, new_w in patches:
            f.seek(off)
            raw = f.read(4)
            if len(raw) != 4:
                raise RuntimeError(f'shsusrd short read @{off:#x}')
            cur = int.from_bytes(raw, 'little')
            if cur == new_w:
                continue
            if cur != old_w:
                raise RuntimeError(
                    f'shsusrd patch mismatch @{off:#x}: {cur:#010x} (expected {old_w:#010x})'
                )
            f.seek(off)
            f.write(new_w.to_bytes(4, 'little'))


lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    (
        'vendor.qti.hardware.fm@1.0',
        'vendor.qti.hardware.data.cne.internal.api@1.0',
        'vendor.qti.hardware.data.cne.internal.constants@1.0',
        'vendor.qti.hardware.data.cne.internal.server@1.0',
        'vendor.qti.hardware.data.connection@1.0',
        'vendor.qti.hardware.data.connection@1.1',
        'vendor.qti.hardware.data.dynamicdds@1.0',
        'vendor.qti.hardware.data.iwlan@1.0',
        'vendor.qti.hardware.data.qmi@1.0',
        'com.qualcomm.qti.dpm.api@1.0',
        'vendor.qti.hardware.dpmservice@1.0',
        'vendor.qti.diaghal@1.0',
        'vendor.qti.imsrtpservice@3.0',
        'vendor.qti.imsrtpservice@3.1',
        'vendor.qti.hardware.qccsyshal@1.0',
        'vendor.qti.hardware.qccsyshal@1.1',
        'vendor.qti.hardware.qccsyshal@1.2',
        'vendor.qti.hardware.qccvndhal@1.0',
        'vendor.qti.hardware.wifidisplaysession@1.0',
    ): lib_fixup_vendor_suffix,
}

blob_fixups: blob_fixups_user_type = {
    (
        'vendor/bin/hw/android.hardware.security.keymint-service-qti',
        'vendor/bin/hw/vendor.semc.hardware.secd@1.1-service',
        'vendor/bin/keyprovd',
        'vendor/lib64/libqtikeymint.so',
        'vendor/lib64/librkp.so',
    ): blob_fixup()
    .add_needed(
        'android.hardware.security.rkp-V3-ndk.so'
    ),
    'vendor/bin/slim_daemon': blob_fixup()
    .add_needed(
        'libc++_shared.so',
    ),
    'vendor/etc/msm_irqbalance.conf': blob_fixup()
    .regex_replace(
        'IGNORED_IRQ=27,23,38', 'IGNORED_IRQ=27,23,38,115,332'
    ),
    'vendor/etc/seccomp_policy/qwesd@2.0.policy': blob_fixup()
    .add_line_if_missing(
        'pipe2: 1'
    ).add_line_if_missing(
        'gettid: 1'
    ),
    (
        'vendor/bin/hw/vendor.semc.hardware.extlight-service.somc',
        'vendor/lib64/vendor.semc.hardware.extlight-V1-ndk_platform.so',
    ): blob_fixup()
    .replace_needed(
        'android.hardware.light-V1-ndk_platform.so', 'android.hardware.light-V1-ndk.so'
    ),
    (
        'vendor/etc/seccomp_policy/wfdhdcphalservice.policy',
    ): blob_fixup()
    .add_line_if_missing(
        'gettid: 1'
    ),
    'vendor/lib64/vendor.libdpmframework.so': blob_fixup()
    .add_needed(
        'libhidlbase_shim.so',
    ),
    'vendor/lib64/libqcodec2_core.so': blob_fixup()
    .add_needed(
        'libcodec2_shim.so'
    ),
    # < 00009680: 6370 7566 7265 712d 6370 7525 6400 0000  cpufreq-cpu%d...
    # < 00009690: 0000 0073 5f61 7070 5f73 746f 7000 2573  ...s_app_stop.%s
    # ---
    # > 00009680: 7468 6572 6d61 6c2d 6370 7566 7265 712d  thermal-cpufreq-
    # > 00009690: 2564 0073 5f61 7070 5f73 746f 7000 2573  %d.s_app_stop.%s
    'vendor/bin/thermal-engine-v2': blob_fixup()
    .binary_regex_replace(b'thermal-cpufreq-%d\x00s_app_stop\x00%s',
                          b'cpufreq-cpu%d\x00\x00\x00\x00\x00\x00s_app_stop\x00%s'),
    'vendor/lib64/hw/fingerprint.default.so': blob_fixup()
    .binary_regex_replace(b'bix.fingerprint', b'fingerprint\x00\x00\x00\x00'),
    'vendor/lib64/nfc_nci.nqx.default.hw.so': blob_fixup()
    .add_needed(
        'libbase_shim.so'
    ),
    'system_ext/lib64/libwfdnative.so': blob_fixup()
    .add_needed(
        'libinput_shim.so'
    ),
    'system_ext/lib64/libwfdmmsrc_system.so': blob_fixup()
    .add_needed(
        'libaudiobase.so',
    )
    .add_needed(
        'libgui_shim.so',
    ),
    'system_ext/lib64/libwfdservice.so': blob_fixup()
    .add_needed(
        'libaudiobase.so',
    )
    .replace_needed(
        'android.media.audio.common.types-V4-cpp.so',
        'android.media.audio.common.types-V5-cpp.so',
    ),
    # Go the uses-native-library .WfdService khong ton tai trong manifest
    'system_ext/priv-app/WfdService/WfdService.apk': blob_fixup()
        .apktool_patch('blob-patches/WfdService.patch'),
    # sm8550 khong co sysfs boot_slpi, tranh shell timeout 61s luc boot
    'vendor/etc/init/init.vendor.sensors.rc': blob_fixup()
        .regex_replace(
            r'[ \t]*exec_background u:r:vendor_qti_init_shell_bg:s0 -- /vendor/bin/init\.qti\.write\.sh /sys/kernel/boot_slpi/boot 1\r?\n\r?\n?',
            '',
        ),
    (
        'vendor/bin/poweropt-service',
        'vendor/lib64/libaodoptfeature.so',
        'vendor/lib64/libapengine.so',
        'vendor/lib64/libdpps.so',
        'vendor/lib64/liblearningmodule.so',
        'vendor/lib64/liboemcrypto.so',
        'vendor/lib64/libpowercore.so',
        'vendor/lib64/libpsmoptfeature.so',
        'vendor/lib64/libsnapdragoncolor-manager.so',
        'vendor/lib64/libstandbyfeature.so',
        'vendor/lib64/libvideooptfeature.so',
    ): blob_fixup()
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v34.so'),
    'system_ext/lib64/vendor.qti.hardware.qccsyshal@1.2-halimpl.so': blob_fixup()
        .replace_needed('libprotobuf-cpp-full.so', 'libprotobuf-cpp-full-21.7.so'),
    'vendor/bin/nv_updater': blob_fixup()
        .replace_needed('libcrypto.so', 'libcrypto-v33.so'),
    # Cirrus DVS keep haptic (stream type 22): tbnz -> b @ 0x48b4d0.
    # SSOT: audio/patch_libar_pal_dvs_keep_haptic.py (idempotent; mismatch -> fail).
    # Bat buoc: moi lan extract/update blobs phai di qua fixup nay.
    'vendor/lib64/libar-pal.so': blob_fixup()
        .call(blob_fixup_dvs_keep_haptic, need_tmp_dir=False),
    # shsusrd: clamp 27 site guard thong ke (counter tran/am) thay vi SIGABRT.
    'vendor/bin/shsusrd': blob_fixup()
        .call(blob_fixup_shsusrd_clamp_stat_guards, need_tmp_dir=False),
}  # fmt: skip

module = ExtractUtilsModule(
    'sm8550-common',
    'sony',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
)

if __name__ == '__main__':
    utils = ExtractUtils.device(module)
    utils.run()
