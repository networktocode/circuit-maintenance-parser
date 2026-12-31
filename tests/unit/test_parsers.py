"""Tests generic for parser."""

import json
import os
from pathlib import Path

import pytest

from circuit_maintenance_parser.errors import ParserError
from circuit_maintenance_parser.parser import EmailDateParser, ICal, Xlsx
from circuit_maintenance_parser.parsers.apple import TextParserApple
from circuit_maintenance_parser.parsers.aquacomms import HtmlParserAquaComms1, SubjectParserAquaComms1
from circuit_maintenance_parser.parsers.att import HtmlParserATT1, XlsxParserATT1
from circuit_maintenance_parser.parsers.aws import HtmlParserAWS1, SubjectParserAWS1, TextParserAWS1
from circuit_maintenance_parser.parsers.bso import HtmlParserBSO1
from circuit_maintenance_parser.parsers.cirion import HtmlParserCirion1
from circuit_maintenance_parser.parsers.cogent import HtmlParserCogent1, SubjectParserCogent1, TextParserCogent1
from circuit_maintenance_parser.parsers.colt import CsvParserColt1, SubjectParserColt1, SubjectParserColt2
from circuit_maintenance_parser.parsers.comcast import HtmlParserComcast1
from circuit_maintenance_parser.parsers.crowncastle import HtmlParserCrownCastle1
from circuit_maintenance_parser.parsers.equinix import HtmlParserEquinix, SubjectParserEquinix
from circuit_maintenance_parser.parsers.flag import HtmlParserFlag1, SubjectParserFlag1
from circuit_maintenance_parser.parsers.globalcloudxchange import HtmlParserGcx1, SubjectParserGcx1
from circuit_maintenance_parser.parsers.google import HtmlParserGoogle1, SubjectParserGoogle1
from circuit_maintenance_parser.parsers.gtt import HtmlParserGTT1
from circuit_maintenance_parser.parsers.hgc import HtmlParserHGC1, HtmlParserHGC2
from circuit_maintenance_parser.parsers.kpn import XlsxParserKPN1
from circuit_maintenance_parser.parsers.lumen import HtmlParserLumen1
from circuit_maintenance_parser.parsers.megaport import HtmlParserMegaport1
from circuit_maintenance_parser.parsers.momentum import HtmlParserMomentum1
from circuit_maintenance_parser.parsers.netflix import TextParserNetflix1
from circuit_maintenance_parser.parsers.pccw import HtmlParserPCCW, SubjectParserPCCW
from circuit_maintenance_parser.parsers.retn import HtmlParserRETN1, SubjectParserRETN1
from circuit_maintenance_parser.parsers.seaborn import (
    HtmlParserSeaborn1,
    HtmlParserSeaborn2,
    SubjectParserSeaborn1,
    SubjectParserSeaborn2,
)
from circuit_maintenance_parser.parsers.sparkle import HtmlParserSparkle1
from circuit_maintenance_parser.parsers.summitig import HtmlParserSummitIG
from circuit_maintenance_parser.parsers.tata import HtmlParserTata, SubjectParserTata
from circuit_maintenance_parser.parsers.telstra import HtmlParserTelstra1, HtmlParserTelstra2
from circuit_maintenance_parser.parsers.telxius import HtmlParserTelxius1, SubjectParserTelxius1
from circuit_maintenance_parser.parsers.turkcell import HtmlParserTurkcell1
from circuit_maintenance_parser.parsers.verizon import HtmlParserVerizon1
from circuit_maintenance_parser.parsers.vodafone import HtmlParserVodafone1, SubjectParserVodafone1
from circuit_maintenance_parser.parsers.windstream import HtmlParserWindstream1
from circuit_maintenance_parser.parsers.zayo import HtmlParserZayo1, SubjectParserZayo1

dir_path = os.path.dirname(os.path.realpath(__file__))


# TODO: As a future breaking change, the output could be fully serializable by default
# Currently, the object contains internal objects (e.g., CircuitImpact) that can't be
# converted into JSON without this encoder.
class NestedEncoder(json.JSONEncoder):
    """Helper Class to encode to JSON recursively calling custom methods."""

    def default(self, o):
        """Expected method to serialize to JSON."""
        if hasattr(o, "to_json"):
            return o.to_json()

        return json.JSONEncoder.default(self, o)


@pytest.mark.parametrize(
    "parser_class, raw_file, results_file",
    [
        # iCal
        (
            ICal,
            Path(dir_path, "data", "ical", "ical1"),
            Path(dir_path, "data", "ical", "ical1_result.json"),
        ),
        (
            ICal,
            Path(dir_path, "data", "ical", "ical2"),
            Path(dir_path, "data", "ical", "ical2_result.json"),
        ),
        (
            ICal,
            Path(dir_path, "data", "ical", "ical3"),
            Path(dir_path, "data", "ical", "ical3_result.json"),
        ),
        (
            ICal,
            Path(dir_path, "data", "ical", "ical4"),
            Path(dir_path, "data", "ical", "ical4_result.json"),
        ),
        (
            ICal,
            Path(dir_path, "data", "ical", "ical5"),
            Path(dir_path, "data", "ical", "ical5_result.json"),
        ),
        (
            ICal,
            Path(dir_path, "data", "ical", "ical6"),
            Path(dir_path, "data", "ical", "ical6_result.json"),
        ),
        (
            ICal,
            Path(dir_path, "data", "ical", "ical7"),
            Path(dir_path, "data", "ical", "ical7_result.json"),
        ),
        # Apple
        (
            TextParserApple,
            Path(dir_path, "data", "apple", "apple1.eml"),
            Path(dir_path, "data", "apple", "apple1_text_parser_result.json"),
        ),
        # AquaComms
        (
            HtmlParserAquaComms1,
            Path(dir_path, "data", "aquacomms", "aquacomms1.eml"),
            Path(dir_path, "data", "aquacomms", "aquacomms1_html_parser_result.json"),
        ),
        (
            SubjectParserAquaComms1,
            Path(dir_path, "data", "aquacomms", "aquacomms1.eml"),
            Path(dir_path, "data", "aquacomms", "aquacomms1_subject_parser_result.json"),
        ),
        # ATT
        (
            HtmlParserATT1,
            Path(dir_path, "data", "att", "att1.eml"),
            Path(dir_path, "data", "att", "att_html_parser_result.json"),
        ),
        (
            HtmlParserATT1,
            Path(dir_path, "data", "att", "att2.eml"),
            Path(dir_path, "data", "att", "att_html_parser_result.json"),
        ),
        (
            HtmlParserATT1,
            Path(dir_path, "data", "att", "att3.eml"),
            Path(dir_path, "data", "att", "att_html_parser_result.json"),
        ),
        (
            XlsxParserATT1,
            Path(dir_path, "data", "att", "att1.xlsx"),
            Path(dir_path, "data", "att", "att1_xlsx_parser_result.json"),
        ),
        (
            XlsxParserATT1,
            Path(dir_path, "data", "att", "att2.xlsx"),
            Path(dir_path, "data", "att", "att2_xlsx_parser_result.json"),
        ),
        (
            XlsxParserATT1,
            Path(dir_path, "data", "att", "att3.xlsx"),
            Path(dir_path, "data", "att", "att3_xlsx_parser_result.json"),
        ),
        # AWS
        (
            TextParserAWS1,
            Path(dir_path, "data", "aws", "aws1.eml"),
            Path(dir_path, "data", "aws", "aws1_text_parser_result.json"),
        ),
        (
            SubjectParserAWS1,
            Path(dir_path, "data", "aws", "aws1.eml"),
            Path(dir_path, "data", "aws", "aws1_subject_parser_result.json"),
        ),
        (
            TextParserAWS1,
            Path(dir_path, "data", "aws", "aws2.eml"),
            Path(dir_path, "data", "aws", "aws2_text_parser_result.json"),
        ),
        (
            SubjectParserAWS1,
            Path(dir_path, "data", "aws", "aws2.eml"),
            Path(dir_path, "data", "aws", "aws2_subject_parser_result.json"),
        ),
        (
            TextParserAWS1,
            Path(dir_path, "data", "aws", "aws3.eml"),
            Path(dir_path, "data", "aws", "aws3_text_parser_result.json"),
        ),
        (
            HtmlParserAWS1,
            Path(dir_path, "data", "aws", "aws4.eml"),
            Path(dir_path, "data", "aws", "aws4_html_parser_result.json"),
        ),
        # BSO
        (
            HtmlParserBSO1,
            Path(dir_path, "data", "bso", "bso1.html"),
            Path(dir_path, "data", "bso", "bso1_result.json"),
        ),
        (
            HtmlParserBSO1,
            Path(dir_path, "data", "bso", "bso2.html"),
            Path(dir_path, "data", "bso", "bso2_result.json"),
        ),
        (
            HtmlParserBSO1,
            Path(dir_path, "data", "bso", "bso3.html"),
            Path(dir_path, "data", "bso", "bso3_result.json"),
        ),
        (
            HtmlParserBSO1,
            Path(dir_path, "data", "bso", "bso4.html"),
            Path(dir_path, "data", "bso", "bso4_result.json"),
        ),
        (
            HtmlParserBSO1,
            Path(dir_path, "data", "bso", "bso5.html"),
            Path(dir_path, "data", "bso", "bso5_result.json"),
        ),
        (
            HtmlParserBSO1,
            Path(dir_path, "data", "bso", "bso6.html"),
            Path(dir_path, "data", "bso", "bso6_result.json"),
        ),
        (
            HtmlParserBSO1,
            Path(dir_path, "data", "bso", "bso7.html"),
            Path(dir_path, "data", "bso", "bso7_result.json"),
        ),
        (
            HtmlParserBSO1,
            Path(dir_path, "data", "bso", "bso1_first.eml"),
            Path(dir_path, "data", "bso", "bso1_result.json"),
        ),
        (
            HtmlParserBSO1,
            Path(dir_path, "data", "bso", "bso2_start.eml"),
            Path(dir_path, "data", "bso", "bso2_result.json"),
        ),
        (
            HtmlParserBSO1,
            Path(dir_path, "data", "bso", "bso3_update.eml"),
            Path(dir_path, "data", "bso", "bso3_result.json"),
        ),
        (
            HtmlParserBSO1,
            Path(dir_path, "data", "bso", "bso4_end.eml"),
            Path(dir_path, "data", "bso", "bso4_result.json"),
        ),
        (
            HtmlParserBSO1,
            Path(dir_path, "data", "bso", "bso5_reminder_multiple_ts.eml"),
            Path(dir_path, "data", "bso", "bso5_result.json"),
        ),
        (
            HtmlParserBSO1,
            Path(dir_path, "data", "bso", "bso6_cancel.eml"),
            Path(dir_path, "data", "bso", "bso6_result.json"),
        ),
        (
            HtmlParserBSO1,
            Path(dir_path, "data", "bso", "bso7_backup_ts.eml"),
            Path(dir_path, "data", "bso", "bso7_result.json"),
        ),
        # Cirion
        (
            HtmlParserCirion1,
            Path(dir_path, "data", "cirion", "cirion1.eml"),
            Path(dir_path, "data", "cirion", "cirion1_result.json"),
        ),
        (
            HtmlParserCirion1,
            Path(dir_path, "data", "cirion", "cirion2.eml"),
            Path(dir_path, "data", "cirion", "cirion2_result.json"),
        ),
        # Cogent
        (
            HtmlParserCogent1,
            Path(dir_path, "data", "cogent", "cogent1.html"),
            Path(dir_path, "data", "cogent", "cogent1_result.json"),
        ),
        (
            HtmlParserCogent1,
            Path(dir_path, "data", "cogent", "cogent2.html"),
            Path(dir_path, "data", "cogent", "cogent2_result.json"),
        ),
        (
            SubjectParserCogent1,
            Path(dir_path, "data", "cogent", "cogent3.eml"),
            Path(dir_path, "data", "cogent", "cogent3_subject_result.json"),
        ),
        (
            TextParserCogent1,
            Path(dir_path, "data", "cogent", "cogent4.eml"),
            Path(dir_path, "data", "cogent", "cogent4_result.json"),
        ),
        # Colt
        (
            CsvParserColt1,
            Path(dir_path, "data", "colt", "colt2.csv"),
            Path(dir_path, "data", "colt", "colt2_result.json"),
        ),
        (
            SubjectParserColt1,
            Path(dir_path, "data", "colt", "colt4.eml"),
            Path(dir_path, "data", "colt", "colt4_subject_parser_1_result.json"),
        ),
        (
            SubjectParserColt2,
            Path(dir_path, "data", "colt", "colt5.eml"),
            Path(dir_path, "data", "colt", "colt5_subject_parser_2_result.json"),
        ),
        (
            SubjectParserColt2,
            Path(dir_path, "data", "colt", "colt6.eml"),
            Path(dir_path, "data", "colt", "colt6_subject_parser_2_result.json"),
        ),
        (
            SubjectParserColt1,
            Path(dir_path, "data", "colt", "colt7.eml"),
            Path(dir_path, "data", "colt", "colt7_subject_parser_1_result.json"),
        ),
        # Comcast
        (
            HtmlParserComcast1,
            Path(dir_path, "data", "comcast", "comcast1.eml"),
            Path(dir_path, "data", "comcast", "comcast1_html_parser_result.json"),
        ),
        (
            HtmlParserComcast1,
            Path(dir_path, "data", "comcast", "comcast2.eml"),
            Path(dir_path, "data", "comcast", "comcast2_html_parser_result.json"),
        ),
        (
            HtmlParserComcast1,
            Path(dir_path, "data", "comcast", "comcast3.eml"),
            Path(dir_path, "data", "comcast", "comcast3_html_parser_result.json"),
        ),
        # Crown Castle Fiber
        (
            HtmlParserCrownCastle1,
            Path(dir_path, "data", "crowncastle", "crowncastle2.html"),
            Path(dir_path, "data", "crowncastle", "crowncastle2_parser_result.json"),
        ),
        (
            HtmlParserCrownCastle1,
            Path(dir_path, "data", "crowncastle", "crowncastle3.html"),
            Path(dir_path, "data", "crowncastle", "crowncastle3_parser_result.json"),
        ),
        (
            HtmlParserCrownCastle1,
            Path(dir_path, "data", "crowncastle", "crowncastle4.html"),
            Path(dir_path, "data", "crowncastle", "crowncastle4_parser_result.json"),
        ),
        (
            HtmlParserCrownCastle1,
            Path(dir_path, "data", "crowncastle", "crowncastle5.html"),
            Path(dir_path, "data", "crowncastle", "crowncastle5_parser_result.json"),
        ),
        (
            HtmlParserCrownCastle1,
            Path(dir_path, "data", "crowncastle", "crowncastle6.html"),
            Path(dir_path, "data", "crowncastle", "crowncastle6_parser_result.json"),
        ),
        (
            HtmlParserCrownCastle1,
            Path(dir_path, "data", "crowncastle", "crowncastle8.html"),
            Path(dir_path, "data", "crowncastle", "crowncastle8_parser_result.json"),
        ),
        (
            HtmlParserCrownCastle1,
            Path(dir_path, "data", "crowncastle", "crowncastle9.html"),
            Path(dir_path, "data", "crowncastle", "crowncastle9_parser_result.json"),
        ),
        (
            HtmlParserCrownCastle1,
            Path(dir_path, "data", "crowncastle", "crowncastle10.html"),
            Path(dir_path, "data", "crowncastle", "crowncastle10_parser_result.json"),
        ),
        # Equinix
        (
            HtmlParserEquinix,
            Path(dir_path, "data", "equinix", "equinix1.eml"),
            Path(dir_path, "data", "equinix", "equinix1_result1.json"),
        ),
        (
            SubjectParserEquinix,
            Path(dir_path, "data", "equinix", "equinix2.eml"),
            Path(dir_path, "data", "equinix", "equinix2_result.json"),
        ),
        (
            HtmlParserEquinix,
            Path(dir_path, "data", "equinix", "equinix3.eml"),
            Path(dir_path, "data", "equinix", "equinix3_result.json"),
        ),
        (
            HtmlParserEquinix,
            Path(dir_path, "data", "equinix", "equinix4.eml"),
            Path(dir_path, "data", "equinix", "equinix4_result.json"),
        ),
        (
            HtmlParserEquinix,
            Path(dir_path, "data", "equinix", "equinix5.eml"),
            Path(dir_path, "data", "equinix", "equinix5_result.json"),
        ),
        (
            HtmlParserEquinix,
            Path(dir_path, "data", "equinix", "equinix6.eml"),
            Path(dir_path, "data", "equinix", "equinix6_result.json"),
        ),
        (
            HtmlParserEquinix,
            Path(dir_path, "data", "equinix", "equinix7.eml"),
            Path(dir_path, "data", "equinix", "equinix7_result.json"),
        ),
        (
            HtmlParserEquinix,
            Path(dir_path, "data", "equinix", "equinix8.eml"),
            Path(dir_path, "data", "equinix", "equinix8_result.json"),
        ),
        (
            HtmlParserEquinix,
            Path(dir_path, "data", "equinix", "equinix9.eml"),
            Path(dir_path, "data", "equinix", "equinix9_result.json"),
        ),
        (
            HtmlParserEquinix,
            Path(dir_path, "data", "equinix", "equinix10.eml"),
            Path(dir_path, "data", "equinix", "equinix10_result.json"),
        ),
        (
            SubjectParserEquinix,
            Path(dir_path, "data", "equinix", "equinix11_subject.eml"),
            Path(dir_path, "data", "equinix", "equinix11_subject_result.json"),
        ),
        # FLAG
        (
            HtmlParserFlag1,
            Path(dir_path, "data", "flag", "flag1.eml"),
            Path(dir_path, "data", "flag", "flag1_result.json"),
        ),
        (
            HtmlParserFlag1,
            Path(dir_path, "data", "flag", "flag2.eml"),
            Path(dir_path, "data", "flag", "flag2_result.json"),
        ),
        (
            HtmlParserFlag1,
            Path(dir_path, "data", "flag", "flag3.eml"),
            Path(dir_path, "data", "flag", "flag3_result.json"),
        ),
        (
            SubjectParserFlag1,
            Path(dir_path, "data", "flag", "flag4_subject.eml"),
            Path(dir_path, "data", "flag", "flag4_subject_result.json"),
        ),
        # Global Cloud Xchange
        (
            HtmlParserGcx1,
            Path(dir_path, "data", "globalcloudxchange", "globalcloudxchange1.eml"),
            Path(dir_path, "data", "globalcloudxchange", "globalcloudxchange1_html_parser_result.json"),
        ),
        (
            SubjectParserGcx1,
            Path(dir_path, "data", "globalcloudxchange", "globalcloudxchange1_subject.eml"),
            Path(dir_path, "data", "globalcloudxchange", "globalcloudxchange1_subject_parser_result.json"),
        ),
        # Google
        (
            HtmlParserGoogle1,
            Path(dir_path, "data", "google", "google1.html"),
            Path(dir_path, "data", "google", "google1_html_parser_result.json"),
        ),
        (
            SubjectParserGoogle1,
            Path(dir_path, "data", "google", "google2_scheduled_subject"),
            Path(dir_path, "data", "google", "google2_scheduled_subject_parser_result.json"),
        ),
        (
            SubjectParserGoogle1,
            Path(dir_path, "data", "google", "google3_completed_subject"),
            Path(dir_path, "data", "google", "google3_completed_subject_parser_result.json"),
        ),
        (
            SubjectParserGoogle1,
            Path(dir_path, "data", "google", "google4_canceled_subject"),
            Path(dir_path, "data", "google", "google4_canceled_subject_parser_result.json"),
        ),
        # GTT
        (
            HtmlParserGTT1,
            Path(dir_path, "data", "gtt", "gtt1.html"),
            Path(dir_path, "data", "gtt", "gtt1_result.json"),
        ),
        (
            HtmlParserGTT1,
            Path(dir_path, "data", "gtt", "gtt2.html"),
            Path(dir_path, "data", "gtt", "gtt2_result.json"),
        ),
        (
            HtmlParserGTT1,
            Path(dir_path, "data", "gtt", "gtt3.html"),
            Path(dir_path, "data", "gtt", "gtt3_result.json"),
        ),
        (
            HtmlParserGTT1,
            Path(dir_path, "data", "gtt", "gtt4.html"),
            Path(dir_path, "data", "gtt", "gtt4_result.json"),
        ),
        (
            HtmlParserGTT1,
            Path(dir_path, "data", "gtt", "gtt5.html"),
            Path(dir_path, "data", "gtt", "gtt5_result.json"),
        ),
        (
            HtmlParserGTT1,
            Path(dir_path, "data", "gtt", "gtt6.html"),
            Path(dir_path, "data", "gtt", "gtt6_result.json"),
        ),
        (
            HtmlParserGTT1,
            Path(dir_path, "data", "gtt", "gtt7.eml"),
            Path(dir_path, "data", "gtt", "gtt7_html_parser_result.json"),
        ),
        (
            ICal,
            Path(dir_path, "data", "gtt", "gtt8"),
            Path(dir_path, "data", "gtt", "gtt8_result.json"),
        ),
        (
            ICal,
            Path(dir_path, "data", "gtt", "gtt9"),
            Path(dir_path, "data", "gtt", "gtt9_result.json"),
        ),
        # HGC
        (
            HtmlParserHGC1,
            Path(dir_path, "data", "hgc", "hgc1.eml"),
            Path(dir_path, "data", "hgc", "hgc1_html_result.json"),
        ),
        (
            HtmlParserHGC2,
            Path(dir_path, "data", "hgc", "hgc2.eml"),
            Path(dir_path, "data", "hgc", "hgc2_html_result.json"),
        ),
        # KPN
        (
            XlsxParserKPN1,
            Path(dir_path, "data", "kpn", "kpn1.xlsx"),
            Path(dir_path, "data", "kpn", "kpn1_xlsx_parser_result.json"),
        ),
        (
            XlsxParserKPN1,
            Path(dir_path, "data", "kpn", "kpn2.xlsx"),
            Path(dir_path, "data", "kpn", "kpn2_xlsx_parser_result.json"),
        ),
        # Lumen
        (
            HtmlParserLumen1,
            Path(dir_path, "data", "lumen", "lumen1.html"),
            Path(dir_path, "data", "lumen", "lumen1_result.json"),
        ),
        (
            HtmlParserLumen1,
            Path(dir_path, "data", "lumen", "lumen2.html"),
            Path(dir_path, "data", "lumen", "lumen2_result.json"),
        ),
        (
            HtmlParserLumen1,
            Path(dir_path, "data", "lumen", "lumen3.html"),
            Path(dir_path, "data", "lumen", "lumen3_result.json"),
        ),
        (
            HtmlParserLumen1,
            Path(dir_path, "data", "lumen", "lumen4.html"),
            Path(dir_path, "data", "lumen", "lumen4_result.json"),
        ),
        (
            HtmlParserLumen1,
            Path(dir_path, "data", "lumen", "lumen5.html"),
            Path(dir_path, "data", "lumen", "lumen5_result.json"),
        ),
        (
            HtmlParserLumen1,
            Path(dir_path, "data", "lumen", "lumen6.html"),
            Path(dir_path, "data", "lumen", "lumen6_result.json"),
        ),
        (
            HtmlParserLumen1,
            Path(dir_path, "data", "lumen", "lumen7.html"),
            Path(dir_path, "data", "lumen", "lumen7_result.json"),
        ),
        (
            HtmlParserLumen1,
            Path(dir_path, "data", "lumen", "lumen8.html"),
            Path(dir_path, "data", "lumen", "lumen8_result.json"),
        ),
        # Megaport
        (
            HtmlParserMegaport1,
            Path(dir_path, "data", "megaport", "megaport1.html"),
            Path(dir_path, "data", "megaport", "megaport1_result.json"),
        ),
        (
            HtmlParserMegaport1,
            Path(dir_path, "data", "megaport", "megaport2.html"),
            Path(dir_path, "data", "megaport", "megaport2_result.json"),
        ),
        # Momentum
        (
            HtmlParserMomentum1,
            Path(dir_path, "data", "momentum", "momentum1.eml"),
            Path(dir_path, "data", "momentum", "momentum1_html_parser_result.json"),
        ),
        # Netflix
        (
            TextParserNetflix1,
            Path(dir_path, "data", "netflix", "netflix1.eml"),
            Path(dir_path, "data", "netflix", "netflix1_text_parser_result.json"),
        ),
        (
            TextParserNetflix1,
            Path(dir_path, "data", "netflix", "netflix2.eml"),
            Path(dir_path, "data", "netflix", "netflix2_text_parser_result.json"),
        ),
        # NTT
        (
            ICal,
            Path(dir_path, "data", "ntt", "ntt1"),
            Path(dir_path, "data", "ntt", "ntt1_result.json"),
        ),
        # PCCW
        (
            ICal,
            Path(dir_path, "data", "pccw", "pccw_planned"),
            Path(dir_path, "data", "pccw", "pccw_planned_result.json"),
        ),
        (
            ICal,
            Path(dir_path, "data", "pccw", "pccw_urgent"),
            Path(dir_path, "data", "pccw", "pccw_urgent_result.json"),
        ),
        (
            ICal,
            Path(dir_path, "data", "pccw", "pccw_amendment"),
            Path(dir_path, "data", "pccw", "pccw_amendment_result.json"),
        ),
        (
            ICal,
            Path(dir_path, "data", "pccw", "pccw_cancellation"),
            Path(dir_path, "data", "pccw", "pccw_cancellation_result.json"),
        ),
        (
            HtmlParserPCCW,
            Path(dir_path, "data", "pccw", "pccw_completion1_body.html"),
            Path(dir_path, "data", "pccw", "pccw_completion1_body_result.json"),
        ),
        (
            SubjectParserPCCW,
            Path(dir_path, "data", "pccw", "pccw_completion1_subject.txt"),
            Path(dir_path, "data", "pccw", "pccw_completion1_subject_result.json"),
        ),
        (
            HtmlParserPCCW,
            Path(dir_path, "data", "pccw", "pccw_completion2_body.html"),
            Path(dir_path, "data", "pccw", "pccw_completion2_body_result.json"),
        ),
        (
            SubjectParserPCCW,
            Path(dir_path, "data", "pccw", "pccw_completion2_subject.txt"),
            Path(dir_path, "data", "pccw", "pccw_completion2_subject_result.json"),
        ),
        # RETN
        (
            HtmlParserRETN1,
            Path(dir_path, "data", "retn", "retn1.eml"),
            Path(dir_path, "data", "retn", "retn1_result.json"),
        ),
        (
            HtmlParserRETN1,
            Path(dir_path, "data", "retn", "retn2.eml"),
            Path(dir_path, "data", "retn", "retn2_result.json"),
        ),
        (
            HtmlParserRETN1,
            Path(dir_path, "data", "retn", "retn3.eml"),
            Path(dir_path, "data", "retn", "retn3_result.json"),
        ),
        (
            SubjectParserRETN1,
            Path(dir_path, "data", "retn", "retn4_subject.eml"),
            Path(dir_path, "data", "retn", "retn4_subject_result.json"),
        ),
        # Seaborn
        (
            HtmlParserSeaborn1,
            Path(dir_path, "data", "seaborn", "seaborn3.eml"),
            Path(dir_path, "data", "seaborn", "seaborn3_html_parser_result.json"),
        ),
        (
            HtmlParserSeaborn2,
            Path(dir_path, "data", "seaborn", "seaborn2.eml"),
            Path(dir_path, "data", "seaborn", "seaborn2_html_parser_result.json"),
        ),
        (
            SubjectParserSeaborn1,
            Path(dir_path, "data", "seaborn", "seaborn3.eml"),
            Path(dir_path, "data", "seaborn", "seaborn3_subject_parser_result.json"),
        ),
        (
            SubjectParserSeaborn2,
            Path(dir_path, "data", "seaborn", "seaborn2.eml"),
            Path(dir_path, "data", "seaborn", "seaborn2_subject_parser_result.json"),
        ),
        # Sparkle
        (
            HtmlParserSparkle1,
            Path(dir_path, "data", "sparkle", "sparkle1.eml"),
            Path(dir_path, "data", "sparkle", "sparkle1_html_parser_result.json"),
        ),
        # SummitIG
        (
            HtmlParserSummitIG,
            Path(dir_path, "data", "summitig", "summitig.eml"),
            Path(dir_path, "data", "summitig", "summitig_html_parser_result.json"),
        ),
        (
            HtmlParserSummitIG,
            Path(dir_path, "data", "summitig", "summitig_utc.eml"),
            Path(dir_path, "data", "summitig", "summitig_utc_html_parser_result.json"),
        ),
        # Tata
        (
            HtmlParserTata,
            Path(dir_path, "data", "tata", "tata_first_reminder_body.html"),
            Path(dir_path, "data", "tata", "tata_first_reminder_body_result.json"),
        ),
        (
            SubjectParserTata,
            Path(dir_path, "data", "tata", "tata_first_reminder_subject.txt"),
            Path(dir_path, "data", "tata", "tata_first_reminder_subject_result.json"),
        ),
        (
            HtmlParserTata,
            Path(dir_path, "data", "tata", "tata_final_reminder_body.html"),
            Path(dir_path, "data", "tata", "tata_final_reminder_body_result.json"),
        ),
        (
            SubjectParserTata,
            Path(dir_path, "data", "tata", "tata_final_reminder_subject.txt"),
            Path(dir_path, "data", "tata", "tata_final_reminder_subject_result.json"),
        ),
        (
            HtmlParserTata,
            Path(dir_path, "data", "tata", "tata_body.html"),
            Path(dir_path, "data", "tata", "tata_body_result.json"),
        ),
        (
            SubjectParserTata,
            Path(dir_path, "data", "tata", "tata_subject.txt"),
            Path(dir_path, "data", "tata", "tata_subject_result.json"),
        ),
        (
            HtmlParserTata,
            Path(dir_path, "data", "tata", "tata_cancellation_body.html"),
            Path(dir_path, "data", "tata", "tata_cancellation_body_result.json"),
        ),
        (
            SubjectParserTata,
            Path(dir_path, "data", "tata", "tata_cancellation_subject.txt"),
            Path(dir_path, "data", "tata", "tata_cancellation_subject_result.json"),
        ),
        (
            HtmlParserTata,
            Path(dir_path, "data", "tata", "tata_completion_body.html"),
            Path(dir_path, "data", "tata", "tata_completion_body_result.json"),
        ),
        (
            SubjectParserTata,
            Path(dir_path, "data", "tata", "tata_completion_subject.txt"),
            Path(dir_path, "data", "tata", "tata_completion_subject_result.json"),
        ),
        (
            HtmlParserTata,
            Path(dir_path, "data", "tata", "tata_extension_body.html"),
            Path(dir_path, "data", "tata", "tata_extension_body_result.json"),
        ),
        (
            SubjectParserTata,
            Path(dir_path, "data", "tata", "tata_extension_subject.txt"),
            Path(dir_path, "data", "tata", "tata_extension_subject_result.json"),
        ),
        (
            HtmlParserTata,
            Path(dir_path, "data", "tata", "tata_reschedule_body.html"),
            Path(dir_path, "data", "tata", "tata_reschedule_body_result.json"),
        ),
        (
            SubjectParserTata,
            Path(dir_path, "data", "tata", "tata_reschedule_subject.txt"),
            Path(dir_path, "data", "tata", "tata_reschedule_subject_result.json"),
        ),
        # Telstra
        (
            HtmlParserTelstra1,
            Path(dir_path, "data", "telstra", "telstra1.html"),
            Path(dir_path, "data", "telstra", "telstra1_result.json"),
        ),
        (
            HtmlParserTelstra1,
            Path(dir_path, "data", "telstra", "telstra2.html"),
            Path(dir_path, "data", "telstra", "telstra2_result.json"),
        ),
        (
            HtmlParserTelstra1,
            Path(dir_path, "data", "telstra", "telstra3.html"),
            Path(dir_path, "data", "telstra", "telstra3_result.json"),
        ),
        (
            HtmlParserTelstra1,
            Path(dir_path, "data", "telstra", "telstra4.html"),
            Path(dir_path, "data", "telstra", "telstra4_result.json"),
        ),
        (
            HtmlParserTelstra1,
            Path(dir_path, "data", "telstra", "telstra5.html"),
            Path(dir_path, "data", "telstra", "telstra5_result.json"),
        ),
        (
            HtmlParserTelstra1,
            Path(dir_path, "data", "telstra", "telstra6.html"),
            Path(dir_path, "data", "telstra", "telstra6_result.json"),
        ),
        (
            HtmlParserTelstra1,
            Path(dir_path, "data", "telstra", "telstra7.html"),
            Path(dir_path, "data", "telstra", "telstra7_result.json"),
        ),
        (
            HtmlParserTelstra2,
            Path(dir_path, "data", "telstra", "telstra8.html"),
            Path(dir_path, "data", "telstra", "telstra8_result.json"),
        ),
        # Telxius
        (
            HtmlParserTelxius1,
            Path(dir_path, "data", "telxius", "telxius1.eml"),
            Path(dir_path, "data", "telxius", "telxius1_result.json"),
        ),
        (
            HtmlParserTelxius1,
            Path(dir_path, "data", "telxius", "telxius2.eml"),
            Path(dir_path, "data", "telxius", "telxius2_result.json"),
        ),
        (
            HtmlParserTelxius1,
            Path(dir_path, "data", "telxius", "telxius3.eml"),
            Path(dir_path, "data", "telxius", "telxius3_result.json"),
        ),
        (
            SubjectParserTelxius1,
            Path(dir_path, "data", "telxius", "telxius4_subject.eml"),
            Path(dir_path, "data", "telxius", "telxius4_subject_result.json"),
        ),
        (
            HtmlParserTelxius1,
            Path(dir_path, "data", "telxius", "telxius5.eml"),
            Path(dir_path, "data", "telxius", "telxius5_result.json"),
        ),
        # Turkcell
        (
            HtmlParserTurkcell1,
            Path(dir_path, "data", "turkcell", "turkcell1.html"),
            Path(dir_path, "data", "turkcell", "turkcell1_result.json"),
        ),
        (
            HtmlParserTurkcell1,
            Path(dir_path, "data", "turkcell", "turkcell2.html"),
            Path(dir_path, "data", "turkcell", "turkcell2_result.json"),
        ),
        # Verizon
        (
            HtmlParserVerizon1,
            Path(dir_path, "data", "verizon", "verizon1.html"),
            Path(dir_path, "data", "verizon", "verizon1_result.json"),
        ),
        (
            HtmlParserVerizon1,
            Path(dir_path, "data", "verizon", "verizon2.html"),
            Path(dir_path, "data", "verizon", "verizon2_result.json"),
        ),
        (
            HtmlParserVerizon1,
            Path(dir_path, "data", "verizon", "verizon3.html"),
            Path(dir_path, "data", "verizon", "verizon3_result.json"),
        ),
        (
            HtmlParserVerizon1,
            Path(dir_path, "data", "verizon", "verizon4.html"),
            Path(dir_path, "data", "verizon", "verizon4_result.json"),
        ),
        (
            HtmlParserVerizon1,
            Path(dir_path, "data", "verizon", "verizon5.html"),
            Path(dir_path, "data", "verizon", "verizon5_result.json"),
        ),
        # Vodafone
        (
            HtmlParserVodafone1,
            Path(dir_path, "data", "vodafone", "vodafone1.eml"),
            Path(dir_path, "data", "vodafone", "vodafone1_result.json"),
        ),
        (
            HtmlParserVodafone1,
            Path(dir_path, "data", "vodafone", "vodafone2.eml"),
            Path(dir_path, "data", "vodafone", "vodafone2_result.json"),
        ),
        (
            HtmlParserVodafone1,
            Path(dir_path, "data", "vodafone", "vodafone3.eml"),
            Path(dir_path, "data", "vodafone", "vodafone3_result.json"),
        ),
        (
            SubjectParserVodafone1,
            Path(dir_path, "data", "vodafone", "vodafone4_subject.eml"),
            Path(dir_path, "data", "vodafone", "vodafone4_subject_result.json"),
        ),
        # Windstream
        (
            HtmlParserWindstream1,
            Path(dir_path, "data", "windstream", "windstream1.eml"),
            Path(dir_path, "data", "windstream", "windstream1_parser_result.json"),
        ),
        # Zayo
        (
            SubjectParserZayo1,
            Path(dir_path, "data", "zayo", "zayo_subject_1.txt"),
            Path(dir_path, "data", "zayo", "zayo_subject_1_result.json"),
        ),
        (
            SubjectParserZayo1,
            Path(dir_path, "data", "zayo", "zayo_subject_2.txt"),
            Path(dir_path, "data", "zayo", "zayo_subject_2_result.json"),
        ),
        (
            HtmlParserZayo1,
            Path(dir_path, "data", "zayo", "zayo1.html"),
            Path(dir_path, "data", "zayo", "zayo1_result.json"),
        ),
        (
            HtmlParserZayo1,
            Path(dir_path, "data", "zayo", "zayo2.html"),
            Path(dir_path, "data", "zayo", "zayo2_result.json"),
        ),
        (
            HtmlParserZayo1,
            Path(dir_path, "data", "zayo", "zayo3.eml"),
            Path(dir_path, "data", "zayo", "zayo3_result.json"),
        ),
        (
            HtmlParserZayo1,
            Path(dir_path, "data", "zayo", "zayo4.eml"),
            Path(dir_path, "data", "zayo", "zayo4_html_parser_result.json"),
        ),
        (
            SubjectParserZayo1,
            Path(dir_path, "data", "zayo", "zayo4.eml"),
            Path(dir_path, "data", "zayo", "zayo4_subject_parser_result.json"),
        ),
        (
            HtmlParserZayo1,
            Path(dir_path, "data", "zayo", "zayo5.eml"),
            Path(dir_path, "data", "zayo", "zayo5_html_parser_result.json"),
        ),
        (
            SubjectParserZayo1,
            Path(dir_path, "data", "zayo", "zayo5.eml"),
            Path(dir_path, "data", "zayo", "zayo5_subject_parser_result.json"),
        ),
        (
            HtmlParserZayo1,
            Path(dir_path, "data", "zayo", "zayo6.eml"),
            Path(dir_path, "data", "zayo", "zayo6_html_parser_result.json"),
        ),
        (
            SubjectParserZayo1,
            Path(dir_path, "data", "zayo", "zayo6.eml"),
            Path(dir_path, "data", "zayo", "zayo6_subject_parser_result.json"),
        ),
        (
            HtmlParserZayo1,
            Path(dir_path, "data", "zayo", "zayo7.eml"),
            Path(dir_path, "data", "zayo", "zayo7_html_parser_result.json"),
        ),
        (
            SubjectParserZayo1,
            Path(dir_path, "data", "zayo", "zayo7.eml"),
            Path(dir_path, "data", "zayo", "zayo7_subject_parser_result.json"),
        ),
        (
            HtmlParserZayo1,
            Path(dir_path, "data", "zayo", "zayo8.eml"),
            Path(dir_path, "data", "zayo", "zayo8_html_parser_result.json"),
        ),
        (
            SubjectParserZayo1,
            Path(dir_path, "data", "zayo", "zayo8_subject.txt"),
            Path(dir_path, "data", "zayo", "zayo8_subject_parser_result.json"),
        ),
        (
            HtmlParserZayo1,
            Path(dir_path, "data", "zayo", "zayo9.eml"),
            Path(dir_path, "data", "zayo", "zayo9_html_parser_result.json"),
        ),
        # Email Date
        (
            EmailDateParser,
            Path(dir_path, "data", "date", "email_date_1"),
            Path(dir_path, "data", "date", "email_date_1_result.json"),
        ),
    ],
)
def test_parsers(parser_class, raw_file, results_file):
    """Tests various parser."""
    with open(raw_file, "rb") as file_obj:
        raw_data = file_obj.read()

    parsed_notifications = parser_class().parse(raw_data, parser_class.get_data_types()[0])

    parsed_notifications = json.loads(json.dumps(parsed_notifications, cls=NestedEncoder))

    with open(results_file, encoding="utf-8") as res_file:
        expected_result = json.load(res_file)

    if parser_class == EmailDateParser:
        assert parsed_notifications == [expected_result]
    else:
        assert parsed_notifications == expected_result


@pytest.mark.parametrize("parser_class", [ICal, EmailDateParser, HtmlParserZayo1, SubjectParserZayo1, Xlsx])
def test_parser_no_data(parser_class):
    """Test parser with no data."""
    with pytest.raises(ParserError):
        parser_class().parse(b"", parser_class.get_data_types()[0])  # pylint: disable=protected-access


def test_openai_parser_import_error():
    """Test OpenAI parser raises ImportError when openai package is not available."""
    from unittest.mock import patch

    from circuit_maintenance_parser.parsers.openai import OpenAIParser

    # Mock the absence of openai package
    with patch("circuit_maintenance_parser.parsers.openai._HAS_OPENAI", False):
        parser = OpenAIParser()
        with pytest.raises(ImportError, match="openai extra is required"):
            parser.get_llm_response("test content")


def test_openai_parser_api_success():
    """Test OpenAI parser with successful API response."""
    import sys
    from unittest.mock import MagicMock, patch

    from circuit_maintenance_parser.parsers.openai import OpenAIParser

    # Mock successful API response
    mock_response = MagicMock()
    mock_response.usage.total_tokens = 100
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = '{"test": "data"}'

    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_response

    # Mock the OpenAI module
    mock_openai_module = MagicMock()
    mock_openai_module.OpenAI.return_value = mock_client

    with patch.dict(sys.modules, {"openai": mock_openai_module}):
        with patch("circuit_maintenance_parser.parsers.openai._HAS_OPENAI", True):
            # Re-import to get the mocked OpenAI
            from circuit_maintenance_parser.parsers import openai as openai_parser

            openai_parser.OpenAI = mock_openai_module.OpenAI

            parser = OpenAIParser()
            result = parser.get_llm_response("test content")

            assert result == {"test": "data"}
            assert parser.tokens_used == 100


def test_openai_parser_api_exception():
    """Test OpenAI parser handles API exceptions."""
    import sys
    from unittest.mock import MagicMock, patch

    from circuit_maintenance_parser.parsers.openai import OpenAIParser

    mock_client = MagicMock()
    mock_client.chat.completions.create.side_effect = Exception("API Error")

    # Mock the OpenAI module
    mock_openai_module = MagicMock()
    mock_openai_module.OpenAI.return_value = mock_client

    with patch.dict(sys.modules, {"openai": mock_openai_module}):
        with patch("circuit_maintenance_parser.parsers.openai._HAS_OPENAI", True):
            from circuit_maintenance_parser.parsers import openai as openai_parser

            openai_parser.OpenAI = mock_openai_module.OpenAI

            parser = OpenAIParser()
            result = parser.get_llm_response("test content")

            assert result is None


def test_openai_parser_invalid_json():
    """Test OpenAI parser handles invalid JSON response."""
    import sys
    from unittest.mock import MagicMock, patch

    from circuit_maintenance_parser.parsers.openai import OpenAIParser

    # Mock API response with invalid JSON
    mock_response = MagicMock()
    mock_response.usage.total_tokens = 50
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = "not valid json"

    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_response

    # Mock the OpenAI module
    mock_openai_module = MagicMock()
    mock_openai_module.OpenAI.return_value = mock_client

    with patch.dict(sys.modules, {"openai": mock_openai_module}):
        with patch("circuit_maintenance_parser.parsers.openai._HAS_OPENAI", True):
            from circuit_maintenance_parser.parsers import openai as openai_parser

            openai_parser.OpenAI = mock_openai_module.OpenAI

            parser = OpenAIParser()
            result = parser.get_llm_response("test content")

            assert result is None


@pytest.mark.parametrize(
    "subject, status",
    [
        ("11/19/2022 Circuit Provider Maintenance - Edina, MN 1-300123456", "CONFIRMED"),
        ("11/19/2022 Emergency Network Maintenance - Edina, MN 1-300123456", "CONFIRMED"),
        ("Correction 06/11/2021 AB987654321-1 Planned Network Maintenance - San Jose, CA 1-300123456", "RE-SCHEDULED"),
        ("11/19/2022 Rescheduled Fiber Maintenance - Edina, MN 1-300123456", "RE-SCHEDULED"),
        ("11/19/2022 Cancellation Fiber Maintenance - Edina, MN 1-300123456", "CANCELLED"),
        ("11/19/2022 Completed Fiber Maintenance - Edina, MN 1-300123456", "COMPLETED"),
        ("11/19/2022 Fiber Maintenance - Edina, MN 1-300123456", "NO-CHANGE"),
    ],
)
def test_subject_parser_cogent1_status(subject, status):
    """Cogent subjects map to a status and carry the impacted order ID."""
    parsed = SubjectParserCogent1().parse_subject(subject)

    assert len(parsed) == 1
    assert parsed[0]["status"] == status
    assert [(circuit.circuit_id, circuit.impact) for circuit in parsed[0]["circuits"]] == [("1-300123456", "OUTAGE")]


@pytest.mark.parametrize(
    "configured_model, expected_model",
    [
        (None, "gpt-6-luna"),
        ("gpt-6.3-astra", "gpt-6.3-astra"),
    ],
)
def test_openai_parser_model_selection(monkeypatch, configured_model, expected_model):
    """Test OpenAI parser uses `PARSER_OPENAI_MODEL` when set, and `gpt-6-luna` otherwise."""
    from unittest.mock import MagicMock, patch

    from circuit_maintenance_parser.parsers import openai as openai_parser

    if configured_model is None:
        monkeypatch.delenv("PARSER_OPENAI_MODEL", raising=False)
    else:
        monkeypatch.setenv("PARSER_OPENAI_MODEL", configured_model)

    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value.choices[0].message.content = "{}"

    with (
        patch.object(openai_parser, "_HAS_OPENAI", True),
        patch.object(openai_parser, "OpenAI", MagicMock(return_value=mock_client), create=True),
    ):
        openai_parser.OpenAIParser().get_llm_response("test content")

    assert mock_client.chat.completions.create.call_args.kwargs["model"] == expected_model
