sub init()
    m.top.functionName = "runClock"
end sub

' Fully self-contained on purpose: Task components run in
' their own thread and cannot see functions defined anywhere
' else in the app (the v1 bug -- the data task died silently
' calling a shared helper, and the clock died with it).
sub runClock()
    months = ["January","February","March","April","May","June","July","August","September","October","November","December"]
    days = ["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"]
    while true
        now = CreateObject("roDateTime")
        now.toLocalTime()
        h = now.getHours()
        hs = StrI(h).trim()
        if h < 10 then hs = "0" + hs
        mins = now.getMinutes()
        ms = StrI(mins).trim()
        if mins < 10 then ms = "0" + ms
        m.top.timestring = hs + ":" + ms
        m.top.datestring = days[now.getDayOfWeek()] + " · " + months[now.getMonth() - 1] + " " + StrI(now.getDayOfMonth()).trim() + " · DURHAM, NC"
        sleep(1000)
    end while
end sub
