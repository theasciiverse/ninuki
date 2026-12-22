/* Asciiverse: Windows stand-in, for wmslib's getdtablesize(). */
#ifndef ASCIIVERSE_SYS_RESOURCE_H
#define ASCIIVERSE_SYS_RESOURCE_H
#define RLIMIT_NOFILE 0
struct rlimit { long rlim_cur, rlim_max; };
static inline int getrlimit(int r, struct rlimit *l)
{ (void)r; l->rlim_cur = l->rlim_max = 2048; return 0; }
#endif
