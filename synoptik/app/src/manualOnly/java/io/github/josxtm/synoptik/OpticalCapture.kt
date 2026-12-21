package io.github.josxtm.synoptik

import java.io.File

// Keep the manual bench and release independent of experimental JNI.
internal val opticalFactory: ((String, File) -> OpticalSession)? = null
