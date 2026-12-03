sub init()
    m.top.functionName = "fetchLoop"
end sub

' Polls the BRINA server's /api/morning feed (Morning Mode,
' Dec 1, 2026). SELF-CONTAINED, same law as DataTask: the
' server address is baked in at package time (the token is
' replaced when zipping; never the shipped value here).
' ~10s between refreshes; any failure keeps the previous
' data on screen -- an ambient face never shows an error.
sub fetchLoop()
    server = "BRINA_SERVER_URL"
    port = CreateObject("roMessagePort")
    while true
        xfer = CreateObject("roUrlTransfer")
        xfer.setMessagePort(port)
        xfer.setUrl(server + "/api/morning?src=quiet")
        if xfer.asyncGetToString() then
            msg = wait(20000, port)
            if type(msg) = "roUrlEvent" and msg.getResponseCode() = 200 then
                parsed = ParseJson(msg.getString())
                if parsed <> invalid then m.top.data = parsed
            end if
        end if
        for i = 0 to 9
            if m.top.poke then
                m.top.poke = false
                exit for
            end if
            sleep(1000)
        end for
    end while
end sub
