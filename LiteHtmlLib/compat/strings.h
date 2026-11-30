#pragma once
#include <string.h>

#ifdef _MSC_VER

#define _CRT_SECURE_NO_WARNINGS
#define _CRT_NONSTDC_NO_DEPRECATE

#define strcasecmp _stricmp
#define strncasecmp _strnicmp

#endif
