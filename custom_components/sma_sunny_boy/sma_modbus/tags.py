"""The SMA tag table for this device family.

SMA encodes every discrete value as a **tag** - a number drawn from one global
namespace shared across all their products. Tag 307 is "Ok" wherever it turns
up, whether as a device condition or a communication status.

:mod:`sma_modbus.enums` turns the closed tag sets into ``IntEnum`` classes, which
is what fields decode to. This module is the flat lookup behind them, covering
every tag the parameter list for this family prints - including the ones on
registers whose tag space is open-ended and therefore not enumerated.

Use it to render a code the model could not map, and to keep a diagnostics dump
readable::

    >>> tag_label(307)
    'Ok'
    >>> tag_key(1130)
    'No'

The table is generated from the manufacturer's parameter list by
``script/extract_tags.py``; edit that, not this file.
"""

from __future__ import annotations

from types import MappingProxyType
from typing import Final

# code -> (SMA short key, manufacturer display text)
TAGS: Final[MappingProxyType[int, tuple[str, str]]] = MappingProxyType(
    {
        27: ("Adj", "Special setting"),
        35: ("Alm", "Fault"),
        51: ("Cls", "Closed"),
        71: ("DevFlt", "Interference device"),
        237: ("GriSwCnt", "Energy meter of grid connection"),
        258: ("GriSwCpy", "Switching status grid relay"),
        295: ("Mpp", "MPP"),
        302: ("None", "-------"),
        303: ("Off", "Off"),
        306: ("OFF-Grid60", "SMA Island mode 60 Hz"),
        307: ("Ok", "Ok"),
        308: ("On", "On"),
        311: ("Opn", "Open"),
        313: ("OFF-Grid50", "SMA Island mode 50 Hz"),
        325: ("phsA", "Phase L1"),
        327: ("phsB", "Phase L2"),
        329: ("phsC", "Phase L3"),
        333: ("PPC", "[GR] PPC"),
        336: ("PrioA", "Contact manufacturer"),
        337: ("PrioC", "Contact installer"),
        338: ("PrioIna", "invalid"),
        353: ("RsEvtCnt", "Reset events"),
        355: ("RsTotWhLog", "Reset energy logger"),
        356: ("RsPermStoOp", "Reset operation inhibition"),
        381: ("Stop", "Stop"),
        388: ("SttOp", "Operation status"),
        409: ("TotOpTms", "Operating time"),
        411: ("TotFeedTms", "Feed-in time"),
        418: ("TotWhOut", "Total yield"),
        438: ("VDE0126-1-1", "[DE] VDE0126-1-1"),
        443: ("VolDCConst", "Constant voltage"),
        455: ("Wrn", "Warning"),
        461: ("SMA", "SMA"),
        557: ("TmpDrt", "Overtemperature"),
        568: ("DoAll", "Execute all"),
        720: ("NetwParaRs", "Reset network parameter"),
        777: ("LangDE", "Deutsch"),
        778: ("LangEN", "English"),
        779: ("LangIT", "Italiano"),
        780: ("LangES", "Español"),
        781: ("LangFR", "Français"),
        782: ("LangEL", "Ελληνικά"),
        783: ("LangKO", "한국어"),
        784: ("LangCS", "Česky"),
        785: ("LangPT", "Português"),
        786: ("LangNL", "Nederlands"),
        796: ("LangSL", "Slovenski"),
        797: ("LangBG", "Български"),
        798: ("LangPL", "Polski"),
        799: ("LangJA", "日本語"),
        802: ("Act", "Active"),
        803: ("Ina", "Inactive"),
        884: ("NoneDrt", "not active"),
        885: ("NoneDsc", "none"),
        886: ("NoneMsg", "none"),
        887: ("NonePrio", "none"),
        1041: ("OvExt", "Overexcited"),
        1042: ("UnExt", "Underexcited"),
        1069: ("VArCtlVol", "Q(V) characteristic curve"),
        1070: ("VArCnstNom", "Q, manual setting in %"),
        1072: ("VArCtlCom", "Q, external setting"),
        1074: ("PFCnst", "cos φ, manual setting"),
        1075: ("PFCtlCom", "cos φ, external setting"),
        1076: ("PFCtlW", "cos φ(P) charac. curve"),
        1077: ("WCnst", "Manual setting in W"),
        1078: ("WCnstNom", "Manual setting in %"),
        1079: ("WCtlCom", "External active power setpoint"),
        1129: ("Yes", "Yes"),
        1130: ("No", "No"),
        1132: ("WCtlHz", "Frequency-dependent active power adapt. P(f)"),
        1146: ("Do", "Execute"),
        1199: ("PPDS", "[CZ] PPDS"),
        1264: ("DGSFl", "Full dynamic grid support"),
        1265: ("DGSPa", "Limited dynamic grid support"),
        1295: ("Stdby", "Standby"),
        1341: ("FltInd", "Fault indication"),
        1342: ("FanCtl", "Fan control"),
        1343: ("SelfCsmp", "Self-consumption"),
        1349: ("ComCtl", "Control via communication"),
        1359: ("BatCha", "Battery bank"),
        1392: ("Flt", "Fault"),
        1393: ("WaitPV", "Waiting for PV voltage"),
        1440: ("ModGri", "Grid mode"),
        1441: ("ModOffGri", "Separate network mode"),
        1467: ("Str", "Start"),
        1469: ("Shtdwn", "Shut down"),
        1480: ("WaitUtil", "Waiting for utilities company"),
        1705: ("HzDrt", "Frequency deviation"),
        1720: ("ConnSpd10", "10 Mbit/s"),
        1721: ("ConnSpd100", "100 Mbit/s"),
        1725: ("NotConn", "No connection"),
        1726: ("HalfDpx", "Half duplex"),
        1727: ("FulDpx", "Full duplex"),
        1749: ("FulStop", "Full stop"),
        1779: ("Dscon", "Separated"),
        1780: ("PubGri", "Public electricity mains"),
        1781: ("IsoGri", "Island mains"),
        1855: ("SocOp", "Stand-alone operation"),
        1975: ("XRefV", "Voltage in V"),
        1976: ("XRefVNom", "Voltage in percentages of Un"),
        1977: ("YRefVarNom", "Var in percentages of Pmax"),
        1978: ("YRefWNom", "Power in percentages of Pmax"),
        1979: ("YRefWNomActl", "Power in percentages of frozen active power"),
        2119: ("Drt", "Derating"),
        2269: ("CrvMod", "Reactive power charact. curve"),
        2270: (
            "VArPFCtlCom",
            "cos φ or Q specification through optimum PV system control",
        ),
        2272: ("YRefEEI", "cos φ (EEI convention)"),
        2291: ("BatWait", "Battery standby"),
        2506: ("UsStp", "Values maintained"),
        2507: ("UsFlb", "Apply fallback values"),
        3053: ("MsSrcMtr", "SMA Energy Meter"),
        3158: ("XRefWNom", "Active power as a percentage of Pmax"),
        3175: ("WCtlHzWMax", "Linear gradient of the maximum active power"),
        3420: ("XRefHz", "Hertz"),
        3421: ("XRefHzDif", "Hertz as the difference from the nominal frequency"),
        3520: ("VDrt", "Voltage deviation"),
        3547: ("MsSrcDev", "Inverter"),
        7510: ("VDE-AR-N4105", "[DE] VDE-AR-N4105"),
        7513: ("VDE-AR-N4105-MP", "[DE] VDE-AR-N4105-MP"),
        7514: ("VDE-AR-N4105-HP", "[DE] VDE-AR-N4105-HP"),
        7517: ("CEI0-21Int", "[IT] CEI 0-21 intern"),
        7518: ("CEI0-21Ext", "[IT] CEI 0-21 extern"),
        7523: ("C10/11/2012", "[BE] C10/11/2012"),
        7527: ("VFR2014", "[FR] VFR2014"),
        7532: ("EN50438_2013", "[EN] EN50438:2013"),
        7533: ("NEN-EN50438_13", "[NL] NEN-EN50438:2013"),
        7536: ("DftEN", "SMA Default"),
        7538: ("SI4777_HS131_13", "[IL] SI4777_HS131_13"),
        7539: ("RD1699/413", "[ES] RD1699/413"),
        7549: ("AS4777.2_2015", "[AU] AS4777.2_2015"),
        7550: ("NRS97-2-1", "[ZA] NRS 097-2-1"),
        7551: ("NT_Ley2057", "[CL] NT_Ley20571"),
        7556: ("MEA2016", "[TH] MEA2016"),
        7557: ("PEA2016", "[TH] PEA2016"),
        7565: ("ABNT_NBR_16149_2013", "[BR] ABNT NBR 16149:2013"),
        7566: ("IE-EN50438_2013", "[EU] IE-EN50438:2013"),
        7567: ("DEWA_2016_intern", "[AE] DEWA 2016 intern"),
        7568: ("DEWA_2016_extern", "[AE] DEWA 2016 extern"),
        7569: ("TOR_D4_2016", "[AT] TOR D4 2016"),
        7573: ("G83/2-1_2018", "[GB] G83/2-1:2018"),
        7574: ("G59/3-4_2018", "[GB] G59/3-4:2018"),
        8001: ("DevClss1", "Solar Inverters"),
        9401: ("SB3.0-1AV-41", "Sunny Boy 3.0"),
        9402: ("SB3.6-1AV-41", "Sunny Boy 3.6"),
        9403: ("SB4.0-1AV-41", "Sunny Boy 4.0"),
        9404: ("SB5.0-1AV-41", "Sunny Boy 5.0"),
        9405: ("SB6.0-1AV-41", "Sunny Boy 6.0"),
        9499: ("TmZnTmSvr", "(UTC-AUTO) Automatic via SMA protocol"),
        9500: ("TmZn+0430Kabul", "(UTC+04:30) Kabul"),
        9501: ("TmZn-0900Alaska", "(UTC-09:00) Alaska"),
        9502: ("TmZn+0300Kuwait", "(UTC+03:00) Kuwait, Riyardh"),
        9503: ("TmZn+0400AbuDhabi", "(UTC+04:00) Abu Dhabi, Muskat"),
        9504: ("TmZn+0300Bagdad", "(UTC+03:00) Baghdad, Istanbul"),
        9505: ("TmZn-0400Atlantik", "(UTC-04:00) Atlantic (Canada)"),
        9506: ("TmZn+0930Darwin", "(UTC+09:30) Darwin"),
        9507: ("TmZn+1000Canberra", "(UTC+10:00) Canberra, Melbourne, Sydney"),
        9508: ("TmZn+0400Baku", "(UTC+04:00) Baku"),
        9509: ("TmZn-0100Azoren", "(UTC-01:00) Azores"),
        9510: ("TmZn-0600Saskatchewan", "(UTC-06:00) Saskatchewan"),
        9511: ("TmZn-0100Kapverden", "(UTC-01:00) Cape Verde Islands"),
        9512: ("TmZn+0400Eriwan", "(UTC+04:00) Yerevan"),
        9513: ("TmZn+0930Adelaide", "(UTC+09:30) Adelaide"),
        9515: ("TmZn+0600Astana", "(UTC+06:00) Astana, Dhaka"),
        9516: ("TmZn-0400Manaus", "(UTC-04:00) Manaus"),
        9517: (
            "TmZn+0100Belgrad",
            "(UTC+01:00) Belgrade, Bratislava, Budapest, Ljubljana, Prague",
        ),
        9518: ("TmZn+0100Sarajevo", "(UTC+01:00) Sarajevo, Skopje, Warsaw, Zagreb"),
        9519: (
            "TmZn+1100Magadan",
            "(UTC+11:00) Magadan, Solomon Islands, New Caledonia",
        ),
        9520: ("TmZn-0600Zentralamerika", "(UTC-06:00) Central America"),
        9522: ("TmZn+0800Peking", "(UTC+08:00) Peking, Chongqing, Hongkong, Urumchi"),
        9523: ("TmZn-1200Westen", "(UTC-12:00) (Western) International Date Line"),
        9524: ("TmZn+0300Nairobi", "(UTC+03:00) Nairobi"),
        9525: ("TmZn+1000Brisbane", "(UTC+10:00) Brisbane"),
        9528: (
            "TmZn-0500NewYork",
            "(UTC-05:00) New York, Miami, Atlanta, Detroit, Toronto",
        ),
        9529: ("TmZn+0200Kairo", "(UTC+02:00) Cairo"),
        9530: ("TmZn+0500Jekaterinburg", "(UTC+05:00) Jekaterinburg"),
        9531: ("TmZn+1200Fidschi", "(UTC+12:00) Fidschi, Marshall Islands"),
        9532: (
            "TmZn+0200Helsinki",
            "(UTC+02:00) Helsinki, Kiev, Riga, Sofia, Tallin, Wilna",
        ),
        9533: ("TmZn+0400Tiflis", "(UTC+04:00) Tiflis"),
        9534: ("TmZn+0000Dublin", "(UTC) Dublin, Edinburgh, Lisbon, London"),
        9535: ("TmZn-0300Groenland", "(UTC-03:00) Greenland"),
        9536: ("TmZn+0000Monrovia", "(UTC) Monrovia, Reykjavík"),
        9537: ("TmZn+0200Athen", "(UTC+02:00) Athens, Bucharest, Istanbul"),
        9538: ("TmZn-1000Hawaii", "(UTC-10:00) Hawaii"),
        9539: ("TmZn+0530Chennai", "(UTC+05:30) Chennai, Kolkata, Mumbai, New Delhi"),
        9541: ("TmZn+0200Jerusalem", "(UTC+02:00) Jerusalem"),
        9542: ("TmZn+0200Amman", "(UTC+02:00) Amman"),
        9543: ("TmZn+0900Seoul", "(UTC+09:00) Seoul"),
        9544: ("TmZn+0800KualaLumpur", "(UTC+08:00) Kuala Lumpur, Singapore"),
        9545: ("TmZn-0200Mittelatlantik", "(UTC-02:00) Central Atlantic"),
        9546: ("TmZn+0200Beirut", "(UTC+02:00) Beirut"),
        9547: ("TmZn-0700Denver", "(UTC-07:00) Denver, Salt Lake City, Calgary"),
        9549: ("TmZn+0630Yangon", "(UTC+06:30) Yangon (Rangoon)"),
        9551: ("TmZn+0200Windhuk", "(UTC+02:00) Windhoek"),
        9552: ("TmZn+0545Katmandu", "(UTC+05:45) Katmandu"),
        9553: ("TmZn+1200Auckland", "(UTC+12:00) Auckland, Wellington"),
        9554: ("TmZn-0330Neufundland", "(UTC-03:30) Newfoundland"),
        9555: ("TmZn+0800Irkutsk", "(UTC+08:00) Irkutsk"),
        9556: ("TmZn+0700Krasnojarsk", "(UTC+07:00) Krasnoyarsk"),
        9557: ("TmZn-0400Santiago", "(UTC-04:00) Santiago"),
        9558: ("TmZn-0800Pacific", "(UTC-08:00) Pacific (USA, Canada)"),
        9559: ("TmZn-0800Tijuana", "(UTC-08:00) Tijuana, Baja California (Mexico)"),
        9560: ("TmZn+0100Bruessel", "(UTC+01:00) Brussels, Copenhagen, Madrid, Paris"),
        9561: ("TmZn+0300Moskau", "(UTC+03:00) Moskow, St. Petersburg, Volgograd"),
        9562: ("TmZn-0300BuenosAires", "(UTC-03:00) Buenos Aires, Santiago"),
        9563: ("TmZn-0500Bogota", "(UTC-05:00) Bogotá, Lima, Quito"),
        9565: ("TmZn-1100Midway", "(UTC-11:00) Midway Islands, Samoa"),
        9566: ("TmZn+0700Bangkok", "(UTC+07:00) Bangkok, Hanoi, Jakarta"),
        9567: ("TmZn+0200Harare", "(UTC+02:00) Harare, Pretoria"),
        9568: ("TmZn+0530SriJayawardenepura", "(UTC+05:30) Sri Jayawardenepura"),
        9569: ("TmZn+0800Taipeh", "(UTC+08:00) Taipeh"),
        9570: ("TmZn+1000Hobart", "(UTC+10:00) Hobart"),
        9571: ("TmZn+0900Osaka", "(UTC+09:00) Osaka, Sapporo, Tokyo"),
        9572: ("TmZn+1300Nukualofa", "(UTC+13:00) Nuku'alofa"),
        9573: ("TmZn-0500Indiana", "(UTC-05:00) Indiana (East)"),
        9574: ("TmZn-0700Arizona", "(UTC-07:00) Arizona"),
        9575: ("TmZn+1000Wladiwostok", "(UTC+10:00) Vladivostok, Magadan"),
        9576: ("TmZn+0800Perth", "(UTC+08:00) Perth"),
        9577: ("TmZn+0100WestZentralafrika", "(UTC+01:00) West.Centr.Africa"),
        9578: (
            "TmZn+0100Amsterdam",
            "(UTC+01:00) Amsterdam, Berlin, Bern, Rome, Stockholm, Vienna",
        ),
        9579: ("TmZn+0500Islamabad", "(UTC+05:00) Islamabad, Karatschi"),
        9580: ("TmZn+1000Guam", "(UTC+10:00) Guam, Port Moresby"),
        9581: ("TmZn+0900Jakutsk", "(UTC+09:00) Yakutsk"),
        9582: ("TmZn+0400Kaukasus", "(UTC+04:00) Caucasian Standard Time"),
        9583: (
            "TmZn-0600Chicago",
            "(UTC-06:00) Chicago, Dallas, Kansas City, Winnipeg",
        ),
        9584: (
            "TmZn-0600GuadalajaraNeu",
            "(UTC-06:00) Guadalajara, Mexico City, Monterrey - new",
        ),
        9586: ("TmZn+0400PortLouis", "(UTC+04:00) Port Louis"),
        9587: (
            "TmZn-0700ChihuahuaNeu",
            "(UTC-07:00) Chihuahua, La Paz, Mazatlan - new",
        ),
        9588: ("TmZn-0300Montevideo", "(UTC-03:00) Montevideo"),
        9589: ("TmZn+0500Taschkent", "(UTC+05:00) Taschkent"),
        9591: ("TmZn-0400LaPaz", "(UTC-04:00) Georgetown, La Paz, San Juan"),
        9592: ("TmZn+0800UlanBator", "(UTC+08:00) Ulan-Bator"),
        9593: ("TmZn-0300Cayenne", "(UTC-03:00) Cayenne"),
        9594: ("TmZn-0400Asuncion", "(UTC-04:00) Asuncion"),
        9595: ("TmZn+1200Petropawlowsk", "(UTC+12:00) Petropavlovsk-Kamtschatski"),
        9596: ("TmZn+0300Minsk", "(UTC+03:00) Minsk"),
        9597: ("TmZn+0700Nowosibirsk", "(UTC+07:00) Novosibirsk"),
        9598: ("TmZn-0400Caracas", "(UTC-04:00) Caracas"),
        16777213: ("NaNStt", "Information not available"),
    }
)


def tag_key(code: int) -> str | None:
    """Return the SMA short key for a tag code, or None if it is unknown."""
    entry = TAGS.get(code)
    return entry[0] if entry else None


def tag_label(code: int) -> str | None:
    """Return the manufacturer's display text for a tag code, or None."""
    entry = TAGS.get(code)
    return entry[1] if entry else None


def describe_tag(code: int) -> str:
    """Return a human-readable rendering of a tag code.

    Falls back to the bare number for a code this family does not document, so
    a diagnostics dump never loses information.
    """
    entry = TAGS.get(code)
    return f"{entry[1]} ({code})" if entry else str(code)
