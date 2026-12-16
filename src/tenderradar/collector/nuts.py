import logging

log = logging.getLogger(__name__)

DEPARTMENT_TO_NUTS = {
    # Île-de-France
    "75": "FR101",
    "77": "FR102",
    "78": "FR103",
    "91": "FR104",
    "92": "FR105",
    "93": "FR106",
    "94": "FR107",
    "95": "FR108",
    # Centre-Val de Loire
    "18": "FRB01",
    "28": "FRB02",
    "36": "FRB03",
    "37": "FRB04",
    "41": "FRB05",
    "45": "FRB06",
    # Bourgogne-Franche-Comté
    "21": "FRC11",
    "58": "FRC12",
    "71": "FRC13",
    "89": "FRC14",
    "25": "FRC21",
    "39": "FRC22",
    "70": "FRC23",
    "90": "FRC24",
    # Normandie
    "14": "FRD11",
    "50": "FRD12",
    "61": "FRD13",
    "27": "FRD21",
    "76": "FRD22",
    # Hauts-de-France
    "59": "FRE11",
    "62": "FRE12",
    "2": "FRE21",
    "60": "FRE22",
    "80": "FRE23",
    # Grand Est
    "67": "FRF11",
    "68": "FRF12",
    "8": "FRF21",
    "10": "FRF22",
    "51": "FRF23",
    "52": "FRF24",
    "54": "FRF31",
    "55": "FRF32",
    "57": "FRF33",
    "88": "FRF34",
    # Pays de la Loire
    "44": "FRG01",
    "49": "FRG02",
    "53": "FRG03",
    "72": "FRG04",
    "85": "FRG05",
    # Bretagne
    "22": "FRH01",
    "29": "FRH02",
    "35": "FRH03",
    "56": "FRH04",
    # Nouvelle-Aquitaine
    "24": "FRI11",
    "33": "FRI12",
    "40": "FRI13",
    "47": "FRI14",
    "64": "FRI15",
    "19": "FRI21",
    "23": "FRI22",
    "87": "FRI23",
    "16": "FRI31",
    "17": "FRI32",
    "79": "FRI33",
    "86": "FRI34",
    # Occitanie
    "11": "FRJ11",
    "30": "FRJ12",
    "34": "FRJ13",
    "48": "FRJ14",
    "66": "FRJ15",
    "9": "FRJ21",
    "12": "FRJ22",
    "31": "FRJ23",
    "32": "FRJ24",
    "46": "FRJ25",
    "65": "FRJ26",
    "81": "FRJ27",
    "82": "FRJ28",
    # Auvergne-Rhône-Alpes
    "3": "FRK11",
    "15": "FRK12",
    "43": "FRK13",
    "63": "FRK14",
    "1": "FRK21",
    "7": "FRK22",
    "26": "FRK23",
    "38": "FRK24",
    "42": "FRK25",
    "69": "FRK26",
    "73": "FRK27",
    "74": "FRK28",
    # Provence-Alpes-Côte d'Azur
    "4": "FRL01",
    "5": "FRL02",
    "6": "FRL03",
    "13": "FRL04",
    "83": "FRL05",
    "84": "FRL06",
    # Corse (BOAMP writes 20A and 20B)
    "20A": "FRM01",
    "20B": "FRM02",
    # Overseas
    "971": "FRY10",
    "972": "FRY20",
    "973": "FRY30",
    "974": "FRY40",
    "976": "FRY50",
}


def to_nuts(departments: list[str]) -> list[str]:
    res = []
    for d in departments:
        code = DEPARTMENT_TO_NUTS.get(d)
        if code is None:
            log.warning("No NUTS code for BOAMP department %s", d)
            code = d
        res.append(code)
    return res
