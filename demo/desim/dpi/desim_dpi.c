/* Jembatan simulator XSim ke tampilan DESim (protokol teks, 127.0.0.1:54321).
 * Menggantikan questa.vpi/modelsim.vpi. Dipanggil sekali per milidetik alat,
 * lalu menahan simulasi supaya tidak mendahului waktu nyata.
 * Fungsi Winsock dimuat saat berjalan karena compiler bawaan Vivado
 * tidak menyertakan header-nya. */
#include <stdio.h>
#include <string.h>
#include <windows.h>

typedef UINT_PTR sock_t;
struct addr_in { short family; unsigned short port; unsigned int ip; char zero[8]; };

static int    (WINAPI *p_startup)(WORD, void *);
static sock_t (WINAPI *p_socket)(int, int, int);
static int    (WINAPI *p_connect)(sock_t, const void *, int);
static int    (WINAPI *p_send)(sock_t, const char *, int, int);
static int    (WINAPI *p_recv)(sock_t, char *, int, int);
static int    (WINAPI *p_ioctl)(sock_t, long, unsigned long *);
static int    (WINAPI *p_lasterr)(void);
static int    (WINAPI *p_close)(sock_t);
static UINT   (WINAPI *p_period)(UINT);

static sock_t s;
static int keys = 0xF, last_led = -1, last_hi = -1, last_lo = -1;
static double lag_max;
static long late_ms, total_ms;
static LARGE_INTEGER freq, t0;
static char line[64];
static int line_len;

static double now_ms(void) {
    LARGE_INTEGER t;
    QueryPerformanceCounter(&t);
    return (double)(t.QuadPart - t0.QuadPart) * 1000.0 / (double)freq.QuadPart;
}

static int send_all(const char *buf) {
    int n = (int)strlen(buf), sent = 0;
    while (sent < n) {
        int rc = p_send(s, buf + sent, n - sent, 0);
        if (rc > 0) sent += rc;
        else if (p_lasterr() == 10035) Sleep(1);   /* WSAEWOULDBLOCK */
        else return 0;
    }
    return 1;
}

int desim_open(void) {
    char wsa[1024];
    unsigned long nonblock = 1;
    struct addr_in a = {2, 0, 0, {0}};
    HMODULE w = LoadLibraryA("ws2_32.dll"), m = LoadLibraryA("winmm.dll");
    if (!w || !m) { printf("Winsock tidak tersedia\n"); fflush(stdout); return 0; }
    p_startup = (void *)GetProcAddress(w, "WSAStartup");
    p_socket  = (void *)GetProcAddress(w, "socket");
    p_connect = (void *)GetProcAddress(w, "connect");
    p_send    = (void *)GetProcAddress(w, "send");
    p_recv    = (void *)GetProcAddress(w, "recv");
    p_ioctl   = (void *)GetProcAddress(w, "ioctlsocket");
    p_lasterr = (void *)GetProcAddress(w, "WSAGetLastError");
    p_close   = (void *)GetProcAddress(w, "closesocket");
    p_period  = (void *)GetProcAddress(m, "timeBeginPeriod");
    p_startup(0x0202, wsa);
    s = p_socket(2, 1, 0);
    a.port = (unsigned short)((54321 >> 8) | ((54321 & 0xFF) << 8));
    a.ip = 0x0100007F;                             /* 127.0.0.1 */
    if (p_connect(s, &a, sizeof a) != 0) {
        printf("Error: could not connect to GUI server\n");
        fflush(stdout);
        return 0;
    }
    p_ioctl(s, 0x8004667E, &nonblock);             /* FIONBIO */
    p_period(1);
    QueryPerformanceFrequency(&freq);
    QueryPerformanceCounter(&t0);
    printf("Connected to server!\n");              /* ditunggu oleh DESim */
    fflush(stdout);
    return 1;
}

/* Mengembalikan 0 kalau GUI meminta berhenti atau menutup koneksi. */
static int poll_gui(void) {
    char buf[256];
    int i, n = p_recv(s, buf, sizeof buf, 0);
    if (n == 0) return 0;
    if (n < 0) return p_lasterr() == 10035;
    for (i = 0; i < n; i++) {
        int idx, val;
        if (buf[i] != '\n') {
            if (line_len < (int)sizeof line - 1) line[line_len++] = buf[i];
            continue;
        }
        line[line_len] = 0;
        line_len = 0;
        if (!strncmp(line, "end", 3)) return 0;
        if (sscanf(line, "KEY %d %d", &idx, &val) == 2 && idx >= 0 && idx < 4)
            keys = val ? (keys | (1 << idx)) : (keys & ~(1 << idx));
    }
    return 1;
}

int desim_sync(int ms, int led, int hex_hi, int hex_lo, int *key) {
    char buf[64];
    double lag = now_ms() - ms;
    int i;

    total_ms = ms;
    if (lag > lag_max) lag_max = lag;
    if (lag > 5.0) late_ms++;

    if (led != last_led) {
        strcpy(buf, "l0000000000\n");
        for (i = 0; i < 10; i++) if (led >> i & 1) buf[10 - i] = '1';
        if (!send_all(buf)) return 0;
        last_led = led;
    }
    if (hex_hi != last_hi || hex_lo != last_lo) {
        sprintf(buf, "h%06x%06x\n", hex_hi, hex_lo);
        if (!send_all(buf)) return 0;
        last_hi = hex_hi;
        last_lo = hex_lo;
    }
    while (now_ms() < ms) Sleep(1);
    if (!poll_gui()) return 0;
    *key = keys;
    return 1;
}

void desim_close(void) {
    printf("Selesai: %ld ms, keterlambatan terbesar %.1f ms, terlambat >5 ms sebanyak %ld kali\n",
           total_ms, lag_max, late_ms);
    fflush(stdout);
    p_close(s);
}
