sub init()
    m.top.functionName = "fetchLoop"
end sub

' Polls the BRINA server's /api/screen feed. SELF-CONTAINED:
' Task threads cannot call functions defined elsewhere in the
' app, so the server address is baked directly into this file
' at package time (the token below is replaced when zipping;
' it is never the shipped value in the repo).
sub fetchLoop()
    server = "BRINA_SERVER_URL"
    port = CreateObject("roMessagePort")
    while true
        xfer = CreateObject("roUrlTransfer")
        xfer.setMessagePort(port)
        xfer.setUrl(server + "/api/screen")
        if xfer.asyncGetToString() then
            msg = wait(8000, port)
            if type(msg) = "roUrlEvent" and msg.getResponseCode() = 200 then
                parsed = ParseJson(msg.getString())
                if parsed <> invalid then m.top.data = parsed
            end if
        end if
        ' ~15s between refreshes, unless the scene pokes us
        ' (OK button = refresh now). Any failure just keeps
        ' the previous data on screen -- an ambient face
        ' never shows an error because the WiFi hiccuped.
        for i = 0 to 14
            if m.top.poke then
                m.top.poke = false
                exit for
            end if
            sleep(1000)
        end for
    end while
end sub
