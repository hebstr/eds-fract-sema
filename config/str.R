.str <-
list(character =
       c("\\p{Zs}{2,}|&#160;" = " ",
         "&amp;" = "&", "&lt;" = "<", "&gt;" = ">", "&#34;|’" = "'",
         '</p>\n<p.+">(<(b|i)>)*(er|è(r|m)e|e)(</(b|i)>)*</p>\n<p.+">' = "e",
         "_PATIENT" = ""),
     markup =
       c("<body.+>" =
           paste("<body",
                 'bgcolor=#262730',
                 'vlink=#777777',
                 'link=#777777>'),
         '(?<=id="page\\d{1,2}-div" style=")' =
           paste("border: 0.5rem solid #262730;",
                 "border-radius:15px;",
                 "background-color:white;"),
         "color:#.{6};" =
           "color:#777777;"))

# save(.str, file = "config/str.RData")
