' BRINAScreen v2.6 (Nov 6, 2026): THREE MODES, his call --
' 0 HOME: background, time, weather. Nothing else.
' 1 DENSE: the everything wall -- sports, portfolio with
'    spark chart, tech & AI with article photos, weather,
'    calendar, top alert with photo, and the (slowed)
'    scrolling ticker along the bottom.
' 2 MUSIC: the screen dims, big album art, small clock.
' UP/DOWN cycles modes. Accent adapts to the wallpaper
' (systemOrange warm / systemBlue cool). Tiny BRINA chip
' only -- no STANDBY, ever. Survival rules unchanged:
' self-contained tasks, StrI always trimmed, invalid
' guards in per-second callbacks.

function N(id as string) as object
    return m.top.findNode(id)
end function

sub init()
    m.server = "BRINA_SERVER_URL"
    m.clockg = N("clockg")
    m.miniG = N("miniG")
    m.clockL = N("clock")
    m.dateL = N("dateline")
    m.miniClockL = N("miniClock")
    m.miniDateL = N("miniDate")
    m.pill = N("pilltext")
    m.dot = N("dot")
    m.pillg = N("pillg")
    m.hint = N("hint")
    m.video = N("wallpaper") : m.video.visible = false
    m.dimveil = N("dimveil")
    ' home
    m.gHome = N("gHome")
    m.hmTemp = N("hmTemp") : m.hmSky = N("hmSky") : m.hmFc = N("hmFc")
    ' dense
    m.gDense = N("gDense")
    m.deSports = N("deSports")
    m.deSym = [] : m.dePri = [] : m.deBad = []
    for i = 0 to 2
        m.deSym.push(N("deSym" + StrI(i).trim()))
        m.dePri.push(N("dePri" + StrI(i).trim()))
        m.deBad.push(N("deBad" + StrI(i).trim()))
    end for
    m.spark = []
    for k = 0 to 19
        m.spark.push(N("sp" + StrI(k).trim()))
    end for
    m.deTechImg = N("deTechImg")
    m.deTechTop = N("deTechTop") : m.deTechList = N("deTechList")
    m.deTemp = N("deTemp") : m.deWea = N("deWea") : m.deFc = N("deFc")
    m.deCal = N("deCal")
    m.alImg = N("alImg") : m.alTeam = N("alTeam")
    m.alHead = N("alHead") : m.alDesc = N("alDesc")
    m.tickerText = N("tickerText")
    m.tickerHalf = 0
    m.tickerTimer = CreateObject("roSGNode", "Timer")
    m.tickerTimer.duration = 0.06
    m.tickerTimer.repeat = true
    m.tickerTimer.observeField("fire", "onTickScroll")
    ' morning
    m.gMorning = N("gMorning")
    m.moGreet = N("moGreet") : m.moDay = N("moDay") : m.moWxIcon = N("moWxIcon")
    m.moMeet = N("moMeet") : m.moMeetSrc = N("moMeetSrc")
    m.moInbox = N("moInbox")
    m.moSports = N("moSports")
    m.moTechList = N("moTechList") : m.moTechImg = N("moTechImg")
    m.moArt = N("moArt") : m.moMuTitle = N("moMuTitle")
    m.moMuArtist = N("moMuArtist") : m.moMuState = N("moMuState")
    m.moArtUri = invalid : m.techImgUri = ""
    m.moSym = [] : m.moPri = [] : m.moBad = [] : m.moSparkG = []
    m.moSub = []
    for i = 0 to 4
        m.moSym.push(N("moSym" + StrI(i).trim()))
        m.moPri.push(N("moPri" + StrI(i).trim()))
        m.moBad.push(N("moBad" + StrI(i).trim()))
        m.moSparkG.push(N("moSparkG" + StrI(i).trim()))
        m.moSub.push(N("moSub" + StrI(i).trim()))
    end for
    m.moClock = N("moClock")
    m.moTicker = N("moTicker") : m.tickN = 0 : m.moTickHalf = 0 : m.moTickBody = ""
    m.moStreak = N("moStreak")
    m.wkBar = []
    for i = 0 to 4
        m.wkBar.push(N("wkBar" + StrI(i).trim()))
    end for
    m.wkK = [] : m.wkU = []
    for i = 0 to 4
        m.wkK.push(N("wkK" + StrI(i).trim()))
    end for
    for i = 0 to 6
        m.wkU.push(N("wkU" + StrI(i).trim()))
    end for
    m.moFore = N("moFore")
    m.moWordH = N("moWordH")
    m.moWord = N("moWord")
    m.moWordDef = N("moWordDef")
    m.moProg = N("moProg") : m.moGit = N("moGit")
    m.moGitTot = N("moGitTot")
    m.moMixPct = N("moMixPct")
    m.moSparkG.push(N("moSparkG5"))
    m.moSparkG.push(N("moNWG"))
    m.moSparkG.push(N("moTempG"))
    m.moSparkG.push(N("moChartG"))
    m.gMoney = N("gMoney") : m.gChart = N("gChart")
    m.moNWVal = N("moNWVal") : m.moNWChg = N("moNWChg")
    m.moHouseVal = N("moHouseVal") : m.moHousePct = N("moHousePct") : m.moHouseBar = N("moHouseBar")
    m.moUpdT = N("moUpdT") : m.moUpdTotal = N("moUpdTotal") : m.moUpdNote = N("moUpdNote") : m.moUpdCycle = N("moUpdCycle")
    m.moDnC = N("moDnC")
    m.dnSeg = []
    for i = 0 to 35
        m.dnSeg.push(N("dn" + StrI(i).trim()))
    end for
    m.lgSw = [] : m.lgTx = []
    for i = 0 to 5
        m.lgSw.push(N("lgSw" + StrI(i).trim()))
        m.lgTx.push(N("lgTx" + StrI(i).trim()))
    end for
    m.hUpdT = N("hUpdT") : m.hUpdTotal = N("hUpdTotal") : m.hUpdNote = N("hUpdNote") : m.hUpdCycle = N("hUpdCycle")
    m.hDnC = N("hDnC")
    m.hdSeg = []
    for i = 0 to 35
        m.hdSeg.push(N("hd" + StrI(i).trim()))
    end for
    m.hLgSw = [] : m.hLgTx = []
    for i = 0 to 5
        m.hLgSw.push(N("hLgSw" + StrI(i).trim()))
        m.hLgTx.push(N("hLgTx" + StrI(i).trim()))
    end for
    m.moChSym = N("moChSym") : m.moChPrice = N("moChPrice") : m.moChPct = N("moChPct") : m.moChHL = N("moChHL")
    m.chartIdx = 0
    m.secSq = [] : m.secSym = [] : m.secPct = []
    for i = 0 to 10
        m.secSq.push(N("secSq" + StrI(i).trim()))
        m.secSym.push(N("secSym" + StrI(i).trim()))
        m.secPct.push(N("secPct" + StrI(i).trim()))
    end for
    m.formDots = []
    for r = 0 to 1
        row = []
        for c = 0 to 4
            row.push(N("fd" + StrI(r).trim() + "_" + StrI(c).trim()))
        end for
        m.formDots.push(row)
    end for
    m.moHasTrack = false
    m.techIdx = 0
    m.sparkW = 132.0 : m.sparkH = 34.0
    m.moBlk = []
    for i = 0 to 34
        m.moBlk.push(N("moBlk" + StrI(i).trim()))
    end for
    m.moData = invalid
    m.moPromoted = false
    ' music
    m.gMusic = N("gMusic")
    m.muArt = N("muArt") : m.muTitle = N("muTitle")
    m.muArtist = N("muArtist") : m.muState = N("muState")
    m.eqMusic = []
    for i = 1 to 5
        nd = N("muEq" + StrI(i).trim())
        if nd <> invalid then m.eqMusic.push(nd)
    end for
    ' adaptive accent wearers
    m.accNodes = []
    accIds = ["acc_dense_0", "acc_dense_1", "acc_dense_2",
              "acc_dense_3", "acc_dense_4", "acc_dense_5", "alTeam"]
    for each aid in accIds
        nd = N(aid)
        if nd <> invalid then m.accNodes.push(nd)
    end for
    m.face = 3
    m.data = invalid
    m.moods = []
    m.themes = []
    m.accent = "0xFFFFFFFF"
    m.tickCount = 0
    m.playing = false
    m.wallpapers = []
    m.wpIndex = 0
    m.wpErrors = 0
    m.wpFailed = false
    m.veil = N("fadeveil")
    m.tint = N("tint")
    m.band = N("band")
    m.artUri = ""
    m.artKey = ""
    m.artRetry = 0
    m.techUri = ""
    m.alertUri = ""
    m.muArt.observeField("loadStatus", "onArtStatus")
    m.wpStart = 0
    m.fadeDir = 0
    m.fadeNext = -1
    m.fadeTimer = CreateObject("roSGNode", "Timer")
    m.fadeTimer.duration = 0.12
    m.fadeTimer.repeat = true
    m.fadeTimer.observeField("fire", "onFadeTick")
    m.video.observeField("state", "onVideoState")
    m.bootTimer = CreateObject("roSGNode", "Timer")
    m.bootTimer.duration = 0.05
    m.bootTimer.repeat = true
    m.bootTimer.observeField("fire", "onBootFade")
    m.bootDelay = CreateObject("roSGNode", "Timer")
    m.bootDelay.duration = 0.9
    m.bootDelay.repeat = false
    m.bootDelay.observeField("fire", "onBootDelay")
    m.bootReady = false
    m.bootFading = false
    m.workoutSel = 0
    m.clockTask = CreateObject("roSGNode", "ClockTask")
    m.clockTask.observeField("timestring", "onClock")
    m.clockTask.control = "RUN"
    m.task = CreateObject("roSGNode", "DataTask")
    m.task.observeField("data", "onData")
    m.task.control = "RUN"
    m.moTask = CreateObject("roSGNode", "MorningTask")
    m.moTask.observeField("data", "onMorning")
    m.moTask.control = "RUN"
    m.bootg = N("bootg") : m.bootT = 0
    m.bootHint = N("bootHint")
    m.moCandleG = N("moCandleG")
    m.candW = [] : m.candB = []
    for i = 0 to 29
        m.candW.push(N("cw" + StrI(i).trim()))
        m.candB.push(N("cb" + StrI(i).trim()))
    end for
    m.bootaudio = N("bootaudio")
    ' 0045 silent variant: no boot gong.
    startKeepAwake()
    setFace(3)
    m.top.setFocus(true)
end sub


sub startKeepAwake()
    ' The Roku screensaver only respects one thing: a
    ' playing video. A silent black loop on the bottom
    ' layer (the wallpaper node, first child = underneath
    ' everything) keeps the board awake indefinitely and
    ' changes nothing visually -- black on black.
    m.keepAwake = true
    content = CreateObject("roSGNode", "ContentNode")
    content.url = "pkg:/videos/black.mp4"
    content.streamFormat = "mp4"
    m.video.content = content
    m.video.visible = true
    m.video.control = "play"
end sub

sub onBootDelay()
    if m.bootReady = true and m.bootFading <> true then
        m.bootFading = true
        m.bootTimer.control = "start"
    end if
end sub


sub onBootFade()
    if m.bootg = invalid then
        m.bootTimer.control = "stop"
        return
    end if
    op = m.bootg.opacity - 0.07
    if op <= 0 then
        m.bootg.opacity = 0
        m.bootg.visible = false
        m.bootTimer.control = "stop"
    else
        m.bootg.opacity = op
    end if
end sub


sub onClock()
    if m.bootg <> invalid and m.bootg.visible = true then
        m.bootT = m.bootT + 1
        if m.bootReady = true and m.bootT >= 2 and m.bootFading <> true then
            m.bootFading = true
            m.bootTimer.control = "start"
        end if
    end if
    if m.face = 3 then
        m.gHome.visible = false : m.gDense.visible = false : m.gMusic.visible = false
        m.gMoney.visible = false : m.gChart.visible = false
        m.clockg.visible = false : m.miniG.visible = false : m.pillg.visible = false
    end if
    m.clockL.text = m.clockTask.timestring
    m.dateL.text = m.clockTask.datestring
    if m.miniClockL <> invalid then
        m.miniClockL.text = m.clockTask.timestring
        m.miniDateL.text = m.clockTask.datestring
    end if
    m.tickCount = m.tickCount + 1
    if m.face = 3 and m.tickCount mod 90 = 0 and m.moData <> invalid and m.moData.tech <> invalid and m.moData.tech.count() > 1 then
        tn = m.moData.tech.count()
        if tn > 6 then tn = 6
        if m.techIdx = invalid then m.techIdx = 0
        m.techIdx = (m.techIdx + 1) mod tn
        fillTech(m.moData)
    end if
    if m.tickCount mod 2 = 0 then
        m.dot.opacity = 1.0
    else
        m.dot.opacity = 0.45
    end if
    if m.playing and m.face = 2 then
        heights = [10, 18, 8, 20, 12]
        for i = 0 to m.eqMusic.count() - 1
            h = heights[(m.tickCount + i * 2) mod 5]
            bar = m.eqMusic[i]
            if bar <> invalid then
                bar.height = h
                bar.translation = [i * 10, 24 - h]
            end if
        end for
    end if
end sub

function fmtNum(v as float) as string
    return Str(v).trim()
end function

function fmtPct(v as float) as string
    s = Str(v).trim()
    if v >= 0 then return "+" + s + "%"
    return s + "%"
end function

function pctColor(v as float) as string
    if v >= 0 then return "0x30D158FF"
    return "0xFF453AFF"
end function

sub fillRow(symN as object, priN as object, badN as object, mk as object)
    if mk = invalid then return
    if symN <> invalid then symN.text = mk.symbol
    if priN <> invalid then priN.text = "$" + fmtNum(mk.price)
    if badN <> invalid then
        if mk.change_abs <> invalid then
            sgn = "-$"
            if mk.change_abs >= 0 then sgn = "+$"
            badN.text = sgn + fmtNum(Abs(mk.change_abs)) + "  " + fmtPct(mk.change_pct)
        else
            badN.text = fmtPct(mk.change_pct)
        end if
        badN.color = pctColor(mk.change_pct)
    end if
end sub

function joinLines(lines as object) as string
    out = ""
    for i = 0 to lines.count() - 1
        if i > 0 then out = out + chr(10)
        out = out + lines[i]
    end for
    return out
end function

function joinWith(lines as object, sep as string) as string
    out = ""
    for i = 0 to lines.count() - 1
        if i > 0 then out = out + sep
        out = out + lines[i]
    end for
    return out
end function

function teamText(d as object) as string
    lines = []
    scores = d.scores
    if scores <> invalid then
        for each g in scores
            if g.state = "in" then
                lines.push(g.away + " " + g.away_score + " @ " + g.home + " " + g.home_score)
                lines.push("   " + g.detail + " " + g.clock)
            else if g.state = "post" then
                lines.push(g.away + " " + g.away_score + " @ " + g.home + " " + g.home_score + " · FINAL")
            else
                lines.push(g.away + " @ " + g.home + " · " + g.time)
            end if
            if lines.count() >= 5 then exit for
        end for
    end if
    if lines.count() = 0 then
        fx = d.fixtures
        if fx <> invalid then
            for each f in fx
                lines.push(f.text)
                lines.push("   " + f.league + " · " + f.time)
                if lines.count() >= 5 then exit for
            end for
        end if
    end if
    if lines.count() = 0 then return "No Knicks, Chelsea," + chr(10) + "or big games today."
    return joinLines(lines)
end function

function firstFixture(d as object) as string
    scores = d.scores
    if scores <> invalid then
        for each g in scores
            if g.state = "in" then
                return g.away + " " + g.away_score + " @ " + g.home + " " + g.home_score + " · " + g.detail
            else if g.state = "post" then
                return g.away + " " + g.away_score + " @ " + g.home + " " + g.home_score + " · FINAL"
            else
                return g.away + " @ " + g.home + " · " + g.time
            end if
        end for
    end if
    fx = d.fixtures
    if fx <> invalid and fx.count() > 0 then return fx[0].text
    return "No games scheduled."
end function

sub onData()
    d = m.task.data
    if d = invalid then return
    m.data = d
    w = d.weather
    if w <> invalid then
        ' home weather trio
        m.hmTemp.text = StrI(w.temp).trim() + "°"
        skyLine = uCase(w.sky) + " · H " + StrI(w.high).trim() + "°  L " + StrI(w.low).trim() + "°"
        if w.rain_pct <> invalid and w.rain_pct > 0 then skyLine = skyLine + " · " + StrI(w.rain_pct).trim() + "% RAIN"
        m.hmSky.text = skyLine
        fcBits = []
        fc = w.forecast
        if fc <> invalid and fc.count() > 0 then
            for each day in fc
                fcBits.push(day.day + " " + StrI(day.high).trim() + "°")
            end for
            m.hmFc.text = joinWith(fcBits, "    ")
        end if
        ' dense weather
        m.deTemp.text = StrI(w.temp).trim() + "°"
        m.deWea.text = skyLine
        m.deFc.text = m.hmFc.text
    end if
    np = d.now_playing
    if np <> invalid and np.title <> invalid and np.title <> "" then
        m.muTitle.text = np.title
        m.muArtist.text = np.artist
        if np.art_uri <> invalid and np.art_uri <> "" and np.art_uri <> m.artUri then
            ' The feed URL is already per-track keyed by the
            ' server -- load it verbatim (2.8: the ?t=
            ' reinvention added a variable, removed here).
            m.artUri = np.art_uri
            m.artKey = np.title + "|" + np.artist
            m.artRetry = 0
            m.muArt.uri = np.art_uri
        end if
        m.playing = (np.playing = true)
        if m.playing then
            m.muState.text = "PLAYING · VOL " + StrI(np.volume).trim()
        else
            m.muState.text = "PAUSED"
        end if
    else
        m.muTitle.text = "Nothing playing"
        m.muArtist.text = "Sonos · Bedroom"
        m.muState.text = ""
        m.playing = false
        if m.artUri <> "" then
            m.artUri = ""
            m.artKey = ""
            m.muArt.uri = "pkg:/images/artblank.png"
        end if
    end if
    th = d.wallpaper_themes
    if th <> invalid then m.themes = th
    md = d.wallpaper_moods
    if md <> invalid then m.moods = md
    m.pill.text = "BRINA"
    fillDense(d)
    fillTicker(d)
    wp = d.wallpapers
    if wp <> invalid and wp.count() > 0 then
        changed = (wp.count() <> m.wallpapers.count())
        if not changed and m.wallpapers.count() > 0 then
            changed = (wp[0] <> m.wallpapers[0])
        end if
        m.wallpapers = wp
        if changed then
            m.wpIndex = 0
            m.wpErrors = 0
            m.wpFailed = false
            playWallpaper()
        end if
    end if
    if m.wpFailed and m.wallpapers.count() > 0 then
        m.wpFailed = false
        m.wpErrors = 0
        m.wpIndex = 0
        playWallpaper()
    end if
    m.top.setFocus(true)
end sub

sub fillSports(d as object)
    scores = d.scores
    if scores <> invalid and scores.count() > 0 then
        m.deSports.text = teamText(d)
        return
    end if
    lines = []
    hl = d.headlines
    if hl <> invalid then
        for each pair in [["CHELSEA", "Chelsea"], ["KNICKS", "Knicks"]]
            arts = hl[pair[1]]
            if arts <> invalid and arts.count() > 0 then
                lines.push(pair[0])
                na = arts.count()
                if na > 2 then na = 2
                for i = 0 to na - 1
                    lines.push(arts[i].headline)
                end for
            end if
        end for
    end if
    fx = d.fixtures
    if fx <> invalid and fx.count() > 0 then lines.push(fx[0].text)
    if lines.count() = 0 then
        m.deSports.text = teamText(d)
    else
        m.deSports.text = joinLines(lines)
    end if
end sub

sub fillDense(d as object)
    fillSports(d)
    mk = d.markets
    if mk <> invalid then
        for i = 0 to 2
            if i < mk.count() then
                fillRow(m.deSym[i], m.dePri[i], m.deBad[i], mk[i])
            end if
        end for
        if mk.count() > 0 then fillSpark(mk[0])
    end if
    tech = d.tech
    if tech <> invalid and tech.count() > 0 then
        m.deTechTop.text = tech[0].title
        rest = []
        for i = 1 to tech.count() - 1
            rest.push(tech[i].title)
        end for
        m.deTechList.text = joinLines(rest)
        stamps = d.img_stamps
        if tech[0].image <> invalid and tech[0].image <> "" then
            uri = m.server + "/api/screen/proxy?k=" + tech[0].image
            if stamps <> invalid and stamps.tech <> invalid then uri = uri + "&s=" + StrI(stamps.tech).trim()
            if uri <> m.techUri then
                m.techUri = uri
                m.deTechImg.uri = uri
            end if
        end if
    end if
    cal = d.calendar
    if cal <> invalid and cal.count() > 0 then
        m.deCal.text = joinLines(cal)
    else
        m.deCal.text = "Calendar clear."
    end if
    ' top alert: Chelsea first, Knicks as fallback
    hl = d.headlines
    team = ""
    story = invalid
    if hl <> invalid then
        if hl["Chelsea"] <> invalid and hl["Chelsea"].count() > 0 then
            team = "CHELSEA"
            story = hl["Chelsea"][0]
        else if hl["Knicks"] <> invalid and hl["Knicks"].count() > 0 then
            team = "KNICKS"
            story = hl["Knicks"][0]
        end if
    end if
    if story <> invalid then
        m.alTeam.text = team
        m.alHead.text = story.headline
        m.alDesc.text = story.description
        stamps2 = d.img_stamps
        if story.image <> invalid and story.image <> "" then
            key = LCase(team) + "0"
            uri2 = m.server + "/api/screen/proxy?k=" + key
            if stamps2 <> invalid and stamps2.team <> invalid then uri2 = uri2 + "&s=" + StrI(stamps2.team).trim()
            if uri2 <> m.alertUri then
                m.alertUri = uri2
                m.alImg.uri = uri2
            end if
        end if
    else
        m.alTeam.text = ""
        m.alHead.text = "No alerts right now."
        m.alDesc.text = ""
    end if
end sub

sub fillSpark(mk as object)
    pts = mk.spark
    if pts = invalid or pts.count() = 0 then return
    lo = pts[0] : hi = pts[0]
    for each v in pts
        if v < lo then lo = v
        if v > hi then hi = v
    end for
    span = hi - lo
    if span <= 0 then span = 1
    colr = pctColor(mk.change_pct)
    for k = 0 to m.spark.count() - 1
        bar = m.spark[k]
        if bar = invalid then continue for
        if k < pts.count() then
            h = 5 + (pts[k] - lo) / span * 39
            bar.height = h
            bar.translation = [k * 14, 52 - h]
            bar.color = colr
            bar.visible = true
        else
            bar.visible = false
        end if
    end for
end sub

sub fillTicker(d as object)
    segs = []
    mk = d.markets
    if mk <> invalid then
        for each q in mk
            segs.push(q.symbol + " $" + fmtNum(q.price) + " " + fmtPct(q.change_pct))
        end for
    end if
    w = d.weather
    if w <> invalid then
        segs.push("DURHAM " + StrI(w.temp).trim() + "° " + uCase(w.sky) + " · H " + StrI(w.high).trim() + "° L " + StrI(w.low).trim() + "°")
    end if
    hl = d.headlines
    if hl <> invalid then
        if hl["Chelsea"] <> invalid and hl["Chelsea"].count() > 0 then segs.push("CHELSEA: " + hl["Chelsea"][0].headline)
        if hl["Knicks"] <> invalid and hl["Knicks"].count() > 0 then segs.push("KNICKS: " + hl["Knicks"][0].headline)
    end if
    tech = d.tech
    if tech <> invalid and tech.count() > 0 then segs.push(tech[0].title)
    segs.push(firstFixture(d))
    body = joinWith(segs, "   •   ")
    if body = "" then body = "BRINA"
    m.tickerText.text = body + "   •   " + body
    m.tickerHalf = (body.len() + 5) * 10
end sub

sub onTickScroll()
    if m.tickerHalf > 0 then
        x = m.tickerText.translation[0] - 2
        if x <= -m.tickerHalf then x = x + m.tickerHalf
        m.tickerText.translation = [x, 15]
    end if
    if m.face = 3 and m.moTickHalf > 0 and m.moTicker <> invalid then
        x = m.moTicker.translation[0] - 2
        if x <= -m.moTickHalf then x = x + m.moTickHalf
        m.moTicker.translation = [x, 699]
    end if
end sub

sub applyAccent()
    for each nd in m.accNodes
        if nd <> invalid then nd.color = m.accent
    end for
    for each bar in m.eqMusic
        if bar <> invalid then bar.color = m.accent
    end for
end sub

sub playWallpaper()
    if m.keepAwake = true then return
    if m.video.visible = false then return
    if m.wallpapers.count() = 0 then return
    url = m.server + m.wallpapers[m.wpIndex]
    content = CreateObject("roSGNode", "ContentNode")
    content.url = url
    if LCase(Right(url, 4)) = ".mov" then
        content.streamFormat = "mov"
    else
        content.streamFormat = "mp4"
    end if
    mood = invalid
    if m.moods <> invalid and m.wpIndex < m.moods.count() then mood = m.moods[m.wpIndex]
    if mood <> invalid and mood.dark = true then
        m.tint.opacity = 0.45
        m.band.opacity = 0.6
    else
        m.tint.opacity = 1.0
        m.band.opacity = 1.0
    end if
    if mood <> invalid and mood.family <> invalid then
        want = "0xFF9F0AFF"
        if mood.family = "warm" then want = "0x0A84FFFF"
        if want <> m.accent then
            m.accent = want
            applyAccent()
        end if
    end if
    m.video.content = content
    m.video.control = "play"
    m.wpStart = m.tickCount
    print("[brina] wallpaper " + StrI(m.wpIndex).trim() + ": " + url)
    m.top.setFocus(true)
end sub

sub onArtStatus()
    if m.muArt.loadStatus = "failed" and m.artUri <> "" and m.artRetry < 2 then
        m.artRetry = m.artRetry + 1
        m.muArt.uri = m.artUri + "&r=" + StrI(m.artRetry).trim()
    end if
end sub

sub onVideoState()
    print("[brina] video state=" + m.video.state)
    if m.keepAwake = true and m.video.state = "finished" then
        m.video.control = "play"
        return
    end if
    if m.video.state = "playing" then m.wpErrors = 0
    if m.video.state = "error" then
        em = m.video.errorMsg
        if em = invalid then em = ""
        print("[brina] video error code=" + StrI(m.video.errorCode).trim() + " msg=" + em)
        m.wpErrors = m.wpErrors + 1
        if m.wallpapers.count() > 0 and m.wpErrors >= m.wallpapers.count() then
            print("[brina] all wallpapers failed; holding gradient until next data refresh")
            m.wpFailed = true
            return
        end if
    end if
    if m.video.state = "finished" then
        if m.wallpapers.count() > 0 then
            if m.tickCount - m.wpStart < 90 then
                m.fadeNext = m.wpIndex
            else
                m.fadeNext = (m.wpIndex + 1) mod m.wallpapers.count()
            end if
            m.fadeDir = 1
            m.fadeTimer.control = "start"
        end if
        return
    end if
    if m.video.state = "error" then
        if m.wallpapers.count() > 0 then
            m.wpIndex = (m.wpIndex + 1) mod m.wallpapers.count()
            playWallpaper()
        end if
    end if
end sub

sub onFadeTick()
    if m.fadeDir = 1 then
        m.video.opacity = m.video.opacity + 0.06
        if m.video.opacity >= 1.0 then
            m.video.opacity = 1.0
            m.wpIndex = m.fadeNext
            playWallpaper()
            m.fadeDir = 2
        end if
    else if m.fadeDir = 2 then
        m.video.opacity = m.video.opacity - 0.06
        if m.video.opacity <= 0 then
            m.video.opacity = 0
            m.fadeDir = 0
            m.fadeTimer.control = "stop"
        end if
    end if
end sub

sub setFace(n as integer)
    m.face = n
    m.gHome.visible = (n = 0)
    m.gDense.visible = (n = 1)
    m.gMusic.visible = (n = 2)
    m.gMorning.visible = (n = 3)
    m.gMoney.visible = (n = 4)
    m.gChart.visible = (n = 5)
    m.clockg.visible = (n = 0)
    m.miniG.visible = (n = 1 or n = 2)
    if m.hint <> invalid then m.hint.visible = (n <> 1 and n <> 4 and n <> 5)
    m.dimveil.opacity = 0
    if n = 2 then m.dimveil.opacity = 0.6
    if n = 4 or n = 5 then m.dimveil.opacity = 0.55
    m.pillg.visible = (n < 3)
    if n = 1 or n = 3 then
        if n = 1 then m.tickerText.translation = [0, 15]
        m.tickerTimer.control = "start"
    else
        m.tickerTimer.control = "stop"
    end if
    if m.data <> invalid then
        if n = 1 then
            fillDense(m.data)
            fillTicker(m.data)
        end if
        if n = 3 and m.moData <> invalid then fillMorning(m.moData)
        if n = 4 and m.moData <> invalid then fillMoney(m.moData)
        if n = 5 and m.moData <> invalid then fillChart(m.moData)
    end if
end sub

sub relay(key as string)
    m.task.poke = true
    t = CreateObject("roSGNode", "RelayTask")
    t.target = m.server + "/api/screen/remote"
    q = chr(34)
    t.payload = "{" + q + "key" + q + ":" + q + key + q + "}"
    t.control = "RUN"
end sub

sub relayPost(path as string, payload as string)
    t = CreateObject("roSGNode", "RelayTask")
    t.target = m.server + path
    t.payload = payload
    t.control = "RUN"
    if m.moTask <> invalid then m.moTask.poke = true
end sub

sub moveWorkoutSel(delta as integer)
    if m.moWorkouts = invalid or m.moWorkouts.count() = 0 then return
    if m.workoutSel = invalid then m.workoutSel = 0
    m.workoutSel = m.workoutSel + delta
    if m.workoutSel < 0 then m.workoutSel = 0
    if m.workoutSel > m.moWorkouts.count() - 1 then m.workoutSel = m.moWorkouts.count() - 1
    if m.moData <> invalid then fillMorning(m.moData)
end sub

sub toggleWorkout()
    if m.moWorkouts = invalid or m.moWorkouts.count() = 0 then return
    if m.workoutSel = invalid then m.workoutSel = 0
    ex = m.moWorkouts[m.workoutSel]
    if ex = invalid then return
    q = chr(34)
    doneVal = "true"
    if ex.done = true then doneVal = "false"
    payload = "{" + q + "name" + q + ":" + q + ex.name + q + "," + q + "done" + q + ":" + doneVal + "}"
    relayPost("/api/workout/complete", payload)
    ex.done = (doneVal = "true")
    m.moWorkouts[m.workoutSel] = ex
    if m.moData <> invalid then fillMorning(m.moData)
end sub

function onKeyEvent(key as string, press as boolean) as boolean
    if not press then return false
    print("[brina] key=" + key)
    if key = "pauseonly" then
        relay("pause")
        return true
    end if
    if key = "playonly" then
        relay("play")
        return true
    end if
    if key = "replay" then
        ' SILENT BUILD (0045): replay is refresh-only here.
        ' The normal build fires the full assembly show.
        if m.moTask <> invalid then m.moTask.poke = true
        return true
    end if
    if m.face = 3 then
        if key = "down" then
            moveWorkoutSel(1)
            return true
        else if key = "up" then
            moveWorkoutSel(-1)
            return true
        else if key = "OK" then
            toggleWorkout()
            return true
        else if key = "info" or key = "options" then
            setFace(4)
            return true
        end if
    end if
    if m.face = 4 or m.face = 5 then
        if key = "back" then
            setFace(3)
        else if key = "info" or key = "options" then
            if m.face = 4 then setFace(5) else setFace(3)
        else if key = "right" or key = "OK" then
            if m.face = 5 then cycleChart(1)
        else if key = "left" then
            if m.face = 5 then cycleChart(-1)
        else if key = "play" or key = "pause" then
            relay("playpause")
        end if
        return true
    end if
    if key = "down" then
        setFace((m.face + 1) mod 4)
        return true
    else if key = "up" then
        setFace((m.face + 3) mod 4)
        return true
    else if key = "OK" then
        m.task.poke = true
        return true
    else if key = "play" or key = "pause" then
        relay("playpause")
        return true
    else if key = "right" then
        relay("next")
        return true
    else if key = "left" then
        relay("prev")
        return true
    else if key = "fastforward" then
        relay("volup")
        return true
    else if key = "rewind" then
        relay("voldown")
        return true
    end if
    return false
end function

' --- Morning face (Dec 1, 2026): face 3, fed by MorningTask
' from /api/morning. Auto-promotes ONCE per channel launch
' when a morning payload arrives and the face is HOME --
' a face he picked himself is never overridden.
sub onMorning()
    d = m.moTask.data
    if d = invalid then return
    m.moData = d
    fillMorning(d)
    if m.bootReady <> true then
        m.bootReady = true
        if m.bootDelay <> invalid then m.bootDelay.control = "start"
    end if
    if d.is_morning = true and not m.moPromoted and m.face = 0 then
        m.moPromoted = true
        setFace(3)
    end if
end sub

sub fillTech(d as object)
    tech = d.tech
    if tech = invalid or tech.count() = 0 then
        m.moTechList.text = "No tech headlines."
        return
    end if
    n = tech.count()
    if n > 6 then n = 6
    if m.techIdx = invalid then m.techIdx = 0
    if m.techIdx >= n then m.techIdx = 0
    lines = []
    for i = 0 to n - 1
        tt = tech[i].title
        if tt = invalid then tt = ""
        if Len(tt) > 42 then tt = Left(tt, 42) + "..."
        pre = "  "
        if i = m.techIdx then pre = "> "
        lines.push(pre + tt)
    end for
    m.moTechList.text = joinLines(lines)
    img = tech[m.techIdx].image
    if m.moTechImg <> invalid and img <> invalid and img <> "" and img <> m.techImgUri then
        m.techImgUri = img
        m.moTechImg.uri = img
    end if
end sub

sub fillMorning(d as object)
    if d = invalid then return
    fillUpdatesHome(d)
    if d.greeting <> invalid and d.greeting <> "" then
        m.moGreet.text = d.greeting + ", " + d.name
    end if
    bits = []
    if d.date <> invalid then bits.push(d.date)
    w = d.weather
    if w <> invalid then
        bits.push(StrI(w.temp).trim() + "° " + uCase(w.sky) + " · H " + StrI(w.high).trim() + "°  L " + StrI(w.low).trim() + "°")
        if w.rain_pct <> invalid and w.rain_pct > 0 then bits.push(StrI(w.rain_pct).trim() + "% RAIN")
    end if
    m.moDay.text = joinWith(bits, "  ·  ")
    if m.moWxIcon <> invalid and w <> invalid and w.sky <> invalid then
        sky = uCase(w.sky)
        icon = "pkg:/images/wx_cloud.png"
        if InStr(1, sky, "THUNDER") > 0 then icon = "pkg:/images/wx_storm.png"
        if InStr(1, sky, "SNOW") > 0 then icon = "pkg:/images/wx_snow.png"
        if InStr(1, sky, "RAIN") > 0 or InStr(1, sky, "DRIZZLE") > 0 or InStr(1, sky, "SHOWER") > 0 then icon = "pkg:/images/wx_rain.png"
        if InStr(1, sky, "CLEAR") > 0 or InStr(1, sky, "SUNNY") > 0 then icon = "pkg:/images/wx_sun.png"
        if InStr(1, sky, "PARTLY") > 0 then icon = "pkg:/images/wx_partly.png"
        m.moWxIcon.uri = icon
    end if
    wd = d.word
    if wd = invalid then wd = {term: "", def: ""}
    if wd.term <> invalid and wd.term <> "" then
        m.moWordH.text = "WORD OF THE DAY"
        m.moWord.text = wd.term
        wdef = ""
        if wd.def <> invalid then wdef = wd.def
        if Len(wdef) > 150 then wdef = Left(wdef, 147) + "..."
        m.moWordDef.text = wdef
    else
        m.moWordH.text = ""
        m.moWord.text = ""
        m.moWordDef.text = ""
    end if
    if d.time <> invalid then m.moClock.text = d.time
    npx = d.now_playing
    if npx = invalid then npx = {title: "", artist: "", art_uri: "", playing: false}
    if npx.title <> invalid and npx.title <> "" then
        m.moMuTitle.text = npx.title
        if npx.artist <> invalid then m.moMuArtist.text = npx.artist
        if m.moArt <> invalid and npx.art_uri <> invalid and npx.art_uri <> "" and npx.art_uri <> m.moArtUri then
            m.moArtUri = npx.art_uri
            m.moArt.uri = npx.art_uri
        end if
        m.moHasTrack = true
        if npx.playing = true then
            m.moMuState.text = "PLAYING — left / right changes track"
        else
            m.moMuState.text = "PAUSED — play button resumes"
        end if
    else
        m.moHasTrack = false
        m.moMuTitle.text = "Nothing playing"
        m.moMuArtist.text = ""
        m.moMuState.text = "PRESS PLAY — MORNING RUNDOWN"
    end if
    if w <> invalid and w.forecast <> invalid and w.forecast.count() > 1 then
        fp = []
        for i = 1 to w.forecast.count() - 1
            if i > 4 then exit for
            fe = w.forecast[i]
            fp.push(fe.day + " " + StrI(fe.high).trim() + "°/" + StrI(fe.low).trim() + "°")
        end for
        m.moFore.text = joinWith(fp, "    ·    ")
    end if
    lines = []
    ms = d.meetings
    if ms <> invalid then
        for each mt in ms
            t = mt.title
            if mt.time <> invalid and mt.time <> "" then t = mt.time + "   " + t
            lines.push(t)
            if lines.count() >= 6 then exit for
        end for
    end if
    if lines.count() = 0 then
        m.moMeet.text = "Nothing scheduled today."
    else
        m.moMeet.text = joinLines(lines)
    end if
    src = d.meetings_source
    if src = "fallback" then
        m.moMeetSrc.text = "FROM YOUR HARD-CODED LIST"
    else if src = "calendar" then
        m.moMeetSrc.text = "GOOGLE CALENDAR"
    else
        m.moMeetSrc.text = ""
    end if
    wk = d.workouts
    m.moWorkouts = wk
    knee = [] : upper = []
    if wk <> invalid then
        for i = 0 to wk.count() - 1
            det = ""
            if wk[i].detail <> invalid then det = wk[i].detail
            if Left(det, 1) = "✓" then det = Mid(det, 10)
            line = wk[i].name
            if det <> "" then line = line + " " + det
            mark = "[ ] "
            if wk[i].done = true then mark = "[x] "
            pre = " "
            if m.workoutSel <> invalid and i = m.workoutSel then pre = ">"
            line = pre + mark + line
            if wk[i].group = "upper" then upper.push(line) else knee.push(line)
        end for
    end if
    for i = 0 to 4
        t = ""
        if i < knee.count() then t = knee[i]
        if m.wkK[i] <> invalid then m.wkK[i].text = t
    end for
    for i = 0 to 6
        t = ""
        if i < upper.count() then t = upper[i]
        if m.wkU[i] <> invalid then m.wkU[i].text = t
    end for
    m.moProg.text = ""
    mk = d.markets
    if mk <> invalid then
        m.sparkW = 132.0 : m.sparkH = 20.0
        for i = 0 to 4
            if i < mk.count() then
                fillRow(m.moSym[i], m.moPri[i], m.moBad[i], mk[i])
                drawSpark(i, mk[i].spark, mk[i].change_pct >= 0)
                if m.moSub[i] <> invalid then m.moSub[i].text = ""
            else
                if m.moSparkG[i] <> invalid then m.moSparkG[i].visible = false
                if m.moSub[i] <> invalid then m.moSub[i].text = ""
            end if
        end for
    end if
    ps = d.portfolio_spark
    if ps <> invalid and ps.count() > 1 then
        pc = 0.0
        if d.portfolio_change <> invalid then pc = d.portfolio_change
        bc = 0.0
        if d.benchmark_change <> invalid then bc = d.benchmark_change
        m.moMixPct.text = "YOU " + fmtPct(pc) + "  ·  S&P " + fmtPct(bc)
        m.moMixPct.color = "0xFFFFFFFF"
        m.sparkW = 300.0 : m.sparkH = 26.0
        drawSpark(5, ps, pc >= 0, d.benchmark_spark)
        m.sparkW = 132.0 : m.sparkH = 20.0
    end if
    m.moSports.text = moSportsText(d)
    ib = d.inbox
    il = []
    if ib <> invalid then
        for i = 0 to ib.count() - 1
            if i >= 3 then exit for
            if ib[i].text <> invalid then il.push(ib[i].text)
        end for
    end if
    if m.moInbox <> invalid then m.moInbox.text = joinLines(il)
    tks = [d.ticker, d.ticker_news, d.ticker_mortgage]
    parts = []
    for q = 0 to 2
        cand = tks[q]
        if cand <> invalid and cand <> "" then parts.push(cand)
    end for
    tbody = joinWith(parts, "   •   ")
    if tbody <> "" and tbody <> m.moTickBody then
        m.moTickBody = tbody
        if m.moTicker <> invalid then
            m.moTicker.text = tbody + "   •   " + tbody
            m.moTicker.translation = [0, 699]
        end if
        m.moTickHalf = (tbody.len() + 5) * 7
    end if
    ww = d.workout_week
    if ww <> invalid and ww.done <> invalid then
        for i = 0 to 4
            if m.wkBar[i] <> invalid then
                if i < ww.done then m.wkBar[i].color = "0x30D158FF" else m.wkBar[i].color = "0x3A3A3CFF"
            end if
        end for
    end if
    if m.moStreak <> invalid then
        st = 0
        if d.workout_streak <> invalid then st = d.workout_streak
        m.moStreak.text = ""
        if st = 1 then m.moStreak.text = "STREAK · 1 DAY"
        if st > 1 then m.moStreak.text = "STREAK · " + StrI(st).trim() + " DAYS"
    end if
    scs = invalid
    if d.sports <> invalid then scs = d.sports.scores
    for r = 0 to 1
        frm = invalid
        if scs <> invalid and r < scs.count() then frm = scs[r].form
        for c = 0 to 4
            dot = m.formDots[r][c]
            if dot <> invalid then
                dc = "0xFFFFFF1F"
                if frm <> invalid and c < frm.count() then
                    if frm[c] = "W" then dc = "0x30D158FF"
                    if frm[c] = "L" then dc = "0xFF453AFF"
                    if frm[c] = "D" then dc = "0x8E8E93FF"
                end if
                dot.color = dc
            end if
        end for
    end for
    if m.face = 4 then fillMoney(d)
    if m.face = 5 then fillChart(d)
    gl = []
    gact = d.activity
    if gact <> invalid then
        for i = 0 to gact.count() - 1
            if i >= 4 then exit for
            gmsg = gact[i].message
            if Len(gmsg) > 38 then gmsg = Left(gmsg, 38) + "..."
            gl.push(gact[i].repo + " · " + gmsg)
        end for
    end if
    if gl.count() = 0 then gl.push("Nothing shipped yet.")
    m.moGit.text = joinLines(gl)
    gdays = d.activity_days
    gtot = 0
    for i = 0 to 34
        gc = 0
        if gdays <> invalid and i < gdays.count() then gc = gdays[i]
        gtot = gtot + gc
        gcol = "0xFFFFFF26"
        if gc = 1 then gcol = "0x30D15866"
        if gc = 2 then gcol = "0x30D15899"
        if gc = 3 then gcol = "0x30D158CC"
        if gc >= 4 then gcol = "0x30D158FF"
        if m.moBlk[i] <> invalid then
            m.moBlk[i].color = gcol
            m.moBlk[i].opacity = 1.0
        end if
    end for
    if gdays <> invalid and gdays.count() > 0 then
        m.moGitTot.text = StrI(gtot).trim() + " commits · last 35 days"
    else
        m.moGitTot.text = ""
    end if
    fillTech(d)
end sub

' Sparkline drawn natively: one thin rotated Rectangle per
' segment between consecutive closes (the server already
' ships 20 closes per symbol in the payload). Green up /
' red down -- Apple semantic colors, the only color left.
sub drawSpark(idx as integer, pts as object, up as boolean, pts2 = invalid as object, colOv = "" as string)
    g = m.moSparkG[idx]
    if g = invalid then return
    if pts = invalid or pts.count() < 2 then
        g.visible = false
        return
    end if
    g.visible = true
    W = m.sparkW : H = m.sparkH
    stp = 3.0 : dotS = 3
    if W > 200 then
        stp = 4.0 : dotS = 4
    end if
    lo = pts[0] : hi = pts[0]
    for each v in pts
        if v < lo then lo = v
        if v > hi then hi = v
    end for
    if pts2 <> invalid and pts2.count() > 1 then
        for each v in pts2
            if v < lo then lo = v
            if v > hi then hi = v
        end for
    end if
    span = hi - lo
    if span <= 0 then span = 1
    col = "0xFF453AFF"
    if up then col = "0x30D158FF"
    if colOv <> "" then col = colOv
    n = pts.count()
    need = 0
    for j = 0 to n - 2
        need = need + Int(W / (n - 1) / stp) + 2
    end for
    n2 = 0
    need2 = 0
    if pts2 <> invalid and pts2.count() > 1 then
        n2 = pts2.count()
        for j = 0 to n2 - 2
            need2 = need2 + Int(W / (n2 - 1) / stp) + 2
        end for
    end if
    segs = g.getChildren(-1, 0)
    while segs.count() < need + need2
        r = CreateObject("roSGNode", "Rectangle")
        g.appendChild(r)
        segs = g.getChildren(-1, 0)
    end while
    di = 0
    for j = 0 to n - 2
        x1 = j * W / (n - 1)
        y1 = H - ((pts[j] - lo) / span) * (H - 4) - 2
        x2 = (j + 1) * W / (n - 1)
        y2 = H - ((pts[j + 1] - lo) / span) * (H - 4) - 2
        steps = Int((x2 - x1) / stp)
        if steps < 1 then steps = 1
        for s = 0 to steps
            tt = s / steps
            r = segs[di]
            r.translation = [x1 + (x2 - x1) * tt - dotS / 2, y1 + (y2 - y1) * tt - dotS / 2]
            r.width = dotS : r.height = dotS : r.rotation = 0
            r.color = col
            r.visible = true
            di = di + 1
        end for
    end for
    if need2 > 0 then
        for j = 0 to n2 - 2
            x1 = j * W / (n2 - 1)
            y1 = H - ((pts2[j] - lo) / span) * (H - 4) - 2
            x2 = (j + 1) * W / (n2 - 1)
            y2 = H - ((pts2[j + 1] - lo) / span) * (H - 4) - 2
            steps = Int((x2 - x1) / stp)
            if steps < 1 then steps = 1
            for s = 0 to steps
                tt = s / steps
                r = segs[di]
                r.translation = [x1 + (x2 - x1) * tt - 1, y1 + (y2 - y1) * tt - 1]
                r.width = 2 : r.height = 2 : r.rotation = 0
                r.color = "0xFFFFFF59"
                r.visible = true
                di = di + 1
            end for
        end for
    end if
    for j = di to segs.count() - 1
        segs[j].visible = false
    end for
end sub

sub drawCandles(cs as object)
    g = m.moCandleG
    if g = invalid then return
    if cs = invalid or cs.count() = 0 then
        g.visible = false
        return
    end if
    g.visible = true
    W = 1140.0 : H = 380.0
    lo = cs[0].l : hi = cs[0].h
    for each c in cs
        if c.l < lo then lo = c.l
        if c.h > hi then hi = c.h
    end for
    span = hi - lo
    if span <= 0 then span = 1
    n = cs.count()
    slot = W / n
    for i = 0 to 29
        wk = m.candW[i] : bd = m.candB[i]
        if wk <> invalid and bd <> invalid then
            if i < n then
                c = cs[i]
                cx = i * slot + slot / 2
                yH = H - ((c.h - lo) / span) * (H - 8) - 4
                yL = H - ((c.l - lo) / span) * (H - 8) - 4
                yO = H - ((c.o - lo) / span) * (H - 8) - 4
                yC = H - ((c.c - lo) / span) * (H - 8) - 4
                col = "0x30D158FF"
                if c.c < c.o then col = "0xFF453AFF"
                yTop = yO
                yBot = yC
                if yC < yO then
                    yTop = yC
                    yBot = yO
                end if
                bh = yBot - yTop
                if bh < 2 then bh = 2
                wk.translation = [cx - 1, yH]
                wk.width = 2 : wk.height = yL - yH
                wk.color = col : wk.visible = true
                bd.translation = [cx - 11, yTop]
                bd.width = 22 : bd.height = bh
                bd.color = col : bd.visible = true
            else
                wk.visible = false
                bd.visible = false
            end if
        end if
    end for
end sub

function moSportsText(d as object) as string
    lines = []
    sp = d.sports
    if sp <> invalid then
        scores = sp.scores
        if scores <> invalid then
            for each g in scores
                if g.state = "in" then
                    lines.push(g.away + " " + g.away_score + " @ " + g.home + " " + g.home_score + " · " + g.detail)
                else if g.state = "post" then
                    lines.push(g.away + " " + g.away_score + " @ " + g.home + " " + g.home_score + " · FINAL")
                else
                    lines.push(g.away + " @ " + g.home + " · " + g.time)
                end if
                if lines.count() >= 3 then exit for
            end for
        end if
        if lines.count() = 0 then
            hl = sp.headlines
            if hl <> invalid then
                for each h in hl
                    lines.push(h.headline)
                    if lines.count() >= 3 then exit for
                end for
            end if
        end if
    end if
    if lines.count() = 0 then return "No games or headlines right now."
    return joinLines(lines)
end function


sub cycleChart(delta as integer)
    if m.moData = invalid or m.moData.series = invalid then return
    n = m.moData.series.count()
    if n = 0 then return
    m.chartIdx = (m.chartIdx + delta + n) mod n
    fillChart(m.moData)
end sub

function fmtMoney(v as float) as string
    frac = Int((v - Int(v)) * 100 + 0.5)
    fs = StrI(frac).trim()
    if Len(fs) < 2 then fs = "0" + fs
    return StrI(Int(v)).trim() + "." + fs
end function


sub fillDonut(cats as object, total as float)
    ramp = ["0xFFFFFFFF", "0xD1D1D6FF", "0xAEAEB2FF", "0x8E8E93FF", "0x636366FF", "0x48484AFF"]
    counts = []
    used = 0
    for i = 0 to cats.count() - 1
        n = Int((cats[i].amount / total) * 36 + 0.5)
        if cats[i].amount > 0 and n < 1 then n = 1
        counts.push(n)
        used = used + n
    end for
    big = 0
    for i = 0 to cats.count() - 1
        if cats[i].amount > cats[big].amount then big = i
    end for
    counts[big] = counts[big] + (36 - used)
    if counts[big] < 0 then counts[big] = 0
    seg = 0
    for i = 0 to cats.count() - 1
        for j = 0 to counts[i] - 1
            if seg > 35 then exit for
            node = m.dnSeg[seg]
            if node <> invalid then
                a = (seg + 0.5) * 0.174533
                node.translation = [108 + 62 * Sin(a) - 11, 93 - 62 * Cos(a) - 6]
                node.rotation = seg * 10 + 5
                node.color = ramp[i]
                node.visible = true
            end if
            seg = seg + 1
        end for
    end for
    for k = seg to 35
        if m.dnSeg[k] <> invalid then m.dnSeg[k].visible = false
    end for
end sub


sub fillUpdates(d as object)
    sp = d.spending
    if sp = invalid then return
    if m.moUpdT <> invalid then m.moUpdT.text = "REMY'S UPDATES"
    if m.moUpdTotal <> invalid and sp.yesterday_total <> invalid then m.moUpdTotal.text = "Yesterday: $" + fmtMoney(sp.yesterday_total) + " spent"
    if m.moUpdNote <> invalid and sp.note <> invalid then m.moUpdNote.text = sp.note
    if m.moUpdCycle <> invalid and sp.cycle_spent <> invalid then m.moUpdCycle.text = sp.cycle_label + "  ·  $" + fmtMoney(sp.cycle_spent) + " of $" + fmtMoney(sp.cycle_budget)
    cats = sp.categories
    if cats <> invalid and cats.count() > 0 and sp.cycle_spent <> invalid and sp.cycle_spent > 0 then
        fillDonut(cats, sp.cycle_spent)
        if m.moDnC <> invalid then m.moDnC.text = "$" + StrI(Int(sp.cycle_spent + 0.5)).trim()
        ramp = ["0xFFFFFFFF", "0xD1D1D6FF", "0xAEAEB2FF", "0x8E8E93FF", "0x636366FF", "0x48484AFF"]
        for i = 0 to 5
            if i < cats.count() then
                pct = Int((cats[i].amount / sp.cycle_spent) * 100 + 0.5)
                if m.lgSw[i] <> invalid then
                    m.lgSw[i].color = ramp[i]
                    m.lgSw[i].visible = true
                end if
                if m.lgTx[i] <> invalid then m.lgTx[i].text = cats[i].name + "  $" + StrI(Int(cats[i].amount + 0.5)).trim() + " · " + StrI(pct).trim() + "%"
            else
                if m.lgSw[i] <> invalid then m.lgSw[i].visible = false
                if m.lgTx[i] <> invalid then m.lgTx[i].text = ""
            end if
        end for
    end if
end sub


sub fillDonutH(cats as object, total as float)
    ramp = ["0xFFFFFFFF", "0xD1D1D6FF", "0xAEAEB2FF", "0x8E8E93FF", "0x636366FF", "0x48484AFF"]
    counts = []
    used = 0
    for i = 0 to cats.count() - 1
        n = Int((cats[i].amount / total) * 36 + 0.5)
        if cats[i].amount > 0 and n < 1 then n = 1
        counts.push(n)
        used = used + n
    end for
    big = 0
    for i = 0 to cats.count() - 1
        if cats[i].amount > cats[big].amount then big = i
    end for
    counts[big] = counts[big] + (36 - used)
    if counts[big] < 0 then counts[big] = 0
    seg = 0
    for i = 0 to cats.count() - 1
        for j = 0 to counts[i] - 1
            if seg > 35 then exit for
            node = m.hdSeg[seg]
            if node <> invalid then
                a = (seg + 0.5) * 0.174533
                node.translation = [108 + 50 * Sin(a) - 11, 94 - 50 * Cos(a) - 6]
                node.rotation = seg * 10 + 5
                node.color = ramp[i]
                node.visible = true
            end if
            seg = seg + 1
        end for
    end for
    for k = seg to 35
        if m.hdSeg[k] <> invalid then m.hdSeg[k].visible = false
    end for
end sub


sub fillUpdatesHome(d as object)
    sp = d.spending
    if sp = invalid then return
    if m.hUpdT <> invalid then m.hUpdT.text = "REMY'S UPDATES"
    if m.hUpdTotal <> invalid and sp.yesterday_total <> invalid then m.hUpdTotal.text = "Yesterday: $" + fmtMoney(sp.yesterday_total) + " spent"
    if m.hUpdNote <> invalid and sp.note <> invalid then m.hUpdNote.text = sp.note
    if m.hUpdCycle <> invalid and sp.cycle_spent <> invalid then m.hUpdCycle.text = sp.cycle_label + "  ·  $" + fmtMoney(sp.cycle_spent) + " of $" + fmtMoney(sp.cycle_budget)
    cats = sp.categories
    if cats <> invalid and cats.count() > 0 and sp.cycle_spent <> invalid and sp.cycle_spent > 0 then
        fillDonutH(cats, sp.cycle_spent)
        if m.hDnC <> invalid then m.hDnC.text = "$" + StrI(Int(sp.cycle_spent + 0.5)).trim()
        ramp = ["0xFFFFFFFF", "0xD1D1D6FF", "0xAEAEB2FF", "0x8E8E93FF", "0x636366FF", "0x48484AFF"]
        for i = 0 to 5
            if i < cats.count() then
                pct = Int((cats[i].amount / sp.cycle_spent) * 100 + 0.5)
                if m.hLgSw[i] <> invalid then
                    m.hLgSw[i].color = ramp[i]
                    m.hLgSw[i].visible = true
                end if
                if m.hLgTx[i] <> invalid then m.hLgTx[i].text = cats[i].name + "  $" + StrI(Int(cats[i].amount + 0.5)).trim() + " · " + StrI(pct).trim() + "%"
            else
                if m.hLgSw[i] <> invalid then m.hLgSw[i].visible = false
                if m.hLgTx[i] <> invalid then m.hLgTx[i].text = ""
            end if
        end for
    end if
end sub


sub fillMoney(d as object)
    if d = invalid or d.money = invalid then return
    mn = d.money
    fillUpdates(d)
    if m.moNWVal <> invalid and mn.value <> invalid then m.moNWVal.text = "$" + fmtNum(mn.value)
    if m.moNWChg <> invalid and mn.change_pct <> invalid then
        m.moNWChg.text = fmtPct(mn.change_pct) + " since tracking began"
        m.moNWChg.color = pctColor(mn.change_pct)
    end if
    if mn.points <> invalid and mn.points.count() > 1 then
        m.sparkW = 660.0 : m.sparkH = 140.0
        drawSpark(6, mn.points, mn.change_pct >= 0)
    end if
    hs = mn.house
    if hs <> invalid then
        if m.moHouseVal <> invalid then m.moHouseVal.text = "$" + StrI(Int(hs.saved + 0.5)).trim() + " of $" + StrI(Int(hs.target + 0.5)).trim()
        if m.moHousePct <> invalid then m.moHousePct.text = StrI(Int(hs.pct + 0.5)).trim() + "%"
        if m.moHouseBar <> invalid then m.moHouseBar.width = 410.0 * hs.pct / 100.0
    end if
    secs = d.sectors
    if secs <> invalid then
        for i = 0 to 10
            if i < secs.count() then
                sc = secs[i]
                if m.secSym[i] <> invalid then m.secSym[i].text = sc.sym
                if m.secPct[i] <> invalid then m.secPct[i].text = fmtPct(sc.change_pct)
                if m.secSq[i] <> invalid then
                    cp = sc.change_pct
                    cc = "0x3A3A3CFF"
                    if cp >= 1.5 then cc = "0x30D158FF"
                    if cp >= 0.5 and cp < 1.5 then cc = "0x30D158B3"
                    if cp > 0.05 and cp < 0.5 then cc = "0x30D15866"
                    if cp <= -1.5 then cc = "0xFF453AFF"
                    if cp <= -0.5 and cp > -1.5 then cc = "0xFF453AB3"
                    if cp < -0.05 and cp > -0.5 then cc = "0xFF453A66"
                    m.secSq[i].color = cc
                end if
            end if
        end for
    end if
end sub

sub fillChart(d as object)
    if d = invalid or d.series = invalid or d.series.count() = 0 then return
    if m.chartIdx >= d.series.count() then m.chartIdx = 0
    s = d.series[m.chartIdx]
    if m.moChSym <> invalid then m.moChSym.text = s.symbol
    if m.moChPrice <> invalid and s.price <> invalid then m.moChPrice.text = "$" + fmtNum(s.price)
    if m.moChPct <> invalid and s.change_pct <> invalid then
        m.moChPct.text = fmtPct(s.change_pct)
        m.moChPct.color = pctColor(s.change_pct)
    end if
    if m.moChHL <> invalid then
        if s.day_high <> invalid and s.day_low <> invalid then
            m.moChHL.text = "DAY HIGH $" + fmtNum(s.day_high) + "  ·  LOW $" + fmtNum(s.day_low) + "  ·  LAST 30 DAYS"
        else
            m.moChHL.text = "LAST 30 DAYS"
        end if
    end if
    if s.candles <> invalid and s.candles.count() > 4 then
        if m.moSparkG[8] <> invalid then m.moSparkG[8].visible = false
        drawCandles(s.candles)
    else if s.spark <> invalid and s.spark.count() > 1 then
        if m.moCandleG <> invalid then m.moCandleG.visible = false
        m.sparkW = 1140.0 : m.sparkH = 380.0
        drawSpark(8, s.spark, s.change_pct >= 0)
    end if
end sub
