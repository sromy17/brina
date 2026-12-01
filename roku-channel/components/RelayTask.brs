sub init()
    m.top.functionName = "sendIt"
end sub

' One-shot fire-and-forget POST (remote key relays to BRINA).
sub sendIt()
    if m.top.target = "" then return
    xfer = CreateObject("roUrlTransfer")
    port = CreateObject("roMessagePort")
    xfer.setMessagePort(port)
    xfer.setUrl(m.top.target)
    xfer.addHeader("Content-Type", "application/json")
    if xfer.asyncPostFromString(m.top.payload) then wait(2500, port)
end sub
