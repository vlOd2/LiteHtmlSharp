#pragma once

#include "CallbackDelegates.h"

using namespace std;
using namespace litehtml;

#if defined(_WIN32)
    #if defined(LITEHTML_STATIC)
        #define LITEHTML_API
    #else
        #define LITEHTML_API __declspec(dllexport)
    #endif
#else
    #if defined(LITEHTML_STATIC)
        #define LITEHTML_API
    #else
        #define LITEHTML_API __attribute__((visibility("default")))
    #endif
#endif

// container functions
extern "C" { LITEHTML_API void Init(DocumentCalls& docCalls, SetCallbacksFunc initCallbacks); }
extern "C" { LITEHTML_API const char* EchoTest(const char* testStr); }
extern "C" { LITEHTML_API DocContainer* CreateDocContainer(); }
extern "C" { LITEHTML_API int GetWidthTest(DocContainer* container); }
extern "C" { LITEHTML_API LiteHtmlDiagnostics GetGlobalDiagnostics(); }
