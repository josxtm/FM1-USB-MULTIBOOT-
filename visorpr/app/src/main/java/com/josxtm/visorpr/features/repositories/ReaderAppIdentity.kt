package com.josxtm.visorpr.features.repositories

import com.josxtm.visorpr.core.github.InstallationReadTransport
import org.json.JSONObject

/** App identity is optional for reader-only use. A missing, incomplete or
 * mixed installation list is never sufficient for separate writer setup. */
internal suspend fun readSingleAppId(transport:InstallationReadTransport):Long? {
    val ids=mutableSetOf<Long>()
    var count=0
    var expected:Int?=null
    for(page in 1..100) {
        val reply=transport.get("/user/installations?per_page=100&page=$page")
        val json=JSONObject(reply.body)
        val total=json.optInt("total_count",-1)
        if(total<0 || (expected!=null && expected!=total)) return null
        expected=total
        val rows=json.getJSONArray("installations")
        for(i in 0 until rows.length()) {
            val id=rows.getJSONObject(i).optLong("app_id",0)
            if(id<=0) return null
            ids+=id
            count++
        }
        if(reply.link?.contains("rel=\"next\"")!=true)
            return ids.singleOrNull()?.takeIf { count==total }
        if(rows.length()==0) return null
    }
    return null
}
