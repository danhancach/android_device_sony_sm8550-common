/* Shim tam thoi: vo hieu hoa HIDL audio service khi chay AIDL audio HAL.
 * Process nay khong duoc dang ky soundtrigger/pal, neu khong se tranh chap
 * AGM/ACDB voi audiohalservice.qti va gay SIGABRT.
 * wsr-debt: ceiling=park HIDL audio.service tren overlay de Audio HAL AIDL boot duoc; upgrade=go android.hardware.audio.service.rc khoi source + vendorimage sach (buoc 2 roadmap)
 */
#include <unistd.h>
int main(void) {
    for (;;) {
        pause();
    }
    return 0;
}
