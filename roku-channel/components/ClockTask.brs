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
        ap = "AM"
        if h >= 12 then ap = "PM"
        h12 = h mod 12
        if h12 = 0 then h12 = 12
        mins = now.getMinutes()
        ms = StrI(mins).trim()
        if mins < 10 then ms = "0" + ms
        m.top.timestring = StrI(h12).trim() + ":" + ms + " " + ap
        m.top.datestring = days[now.getDayOfWeek()] + " · " + months[now.getMonth() - 1] + " " + StrI(now.getDayOfMonth()).trim() + " · DURHAM, NC"
        sleep(1000)
    end while
end sub
