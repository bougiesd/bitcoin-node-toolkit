#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>
#include <stdatomic.h>
#include <sys/time.h>
#include <unistd.h>
#include <CommonCrypto/CommonDigest.h>

atomic_bool found = 0;
atomic_uint_fast64_t total_hashes = 0;
int num_threads = 1;

void* worker(void* arg) {
    uint64_t nonce = *(int*)arg, count = 0;
    uint8_t hdr[80] = {0x42}, h1[32], h2[32];
    while (!atomic_load(&found)) {
        memcpy(hdr + 72, &nonce, 8);
        CC_SHA256(hdr, 80, h1);
        CC_SHA256(h1, 32, h2);
        if ((++count & 0xFFFF) == 0) atomic_fetch_add(&total_hashes, 0x10000);
        if (h2[0] == 0 && h2[1] == 0 && h2[2] == 0 && (h2[3] & 0xF0) == 0) atomic_store(&found, 1);
        nonce += num_threads;
    }
    return NULL;
}

int main() {
    num_threads = (int)sysconf(_SC_NPROCESSORS_ONLN);
    struct timeval s, e;
    gettimeofday(&s, NULL);
    pthread_t t[num_threads]; int ids[num_threads];
    for (int i = 0; i < num_threads; i++) { ids[i] = i; pthread_create(&t[i], NULL, worker, &ids[i]); }
    for (int i = 0; i < num_threads; i++) pthread_join(t[i], NULL);
    gettimeofday(&e, NULL);
    double sec = (e.tv_sec - s.tv_sec) + (e.tv_usec - s.tv_usec) / 1e6;
    printf("Solved 7-zero target across %d cores at %.2f MH/s\n", num_threads, (atomic_load(&total_hashes) / sec) / 1e6);
    return 0;
}
