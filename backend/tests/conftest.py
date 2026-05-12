import pytest


@pytest.fixture
def sample_ckl_bytes():
    return b"""<?xml version="1.0" encoding="UTF-8"?>
<CHECKLIST>
  <ASSET>
    <HOST_NAME>WIN-SERVER-01</HOST_NAME>
    <HOST_IP>192.168.1.10</HOST_IP>
    <HOST_FQDN>win-server-01.example.com</HOST_FQDN>
    <HOST_MAC>00:11:22:33:44:55</HOST_MAC>
  </ASSET>
  <STIGS>
    <iSTIG>
      <STIG_INFO>
        <SI_DATA><SID_NAME>stigTitle</SID_NAME><SID_DATA>Windows Server 2022 STIG</SID_DATA></SI_DATA>
        <SI_DATA><SID_NAME>stigID</SID_NAME><SID_DATA>Windows_Server_2022_STIG</SID_DATA></SI_DATA>
        <SI_DATA><SID_NAME>version</SID_NAME><SID_DATA>1</SID_DATA></SI_DATA>
        <SI_DATA><SID_NAME>releaseinfo</SID_NAME><SID_DATA>Release 1</SID_DATA></SI_DATA>
      </STIG_INFO>
      <VULN>
        <STIG_DATA><VULN_ATTRIBUTE>Vuln_Num</VULN_ATTRIBUTE><ATTRIBUTE_DATA>V-254254</ATTRIBUTE_DATA></STIG_DATA>
        <STIG_DATA><VULN_ATTRIBUTE>Rule_ID</VULN_ATTRIBUTE><ATTRIBUTE_DATA>SV-254254r958364_rule</ATTRIBUTE_DATA></STIG_DATA>
        <STIG_DATA><VULN_ATTRIBUTE>Group_Title</VULN_ATTRIBUTE><ATTRIBUTE_DATA>SRG-OS-000001-GPOS-00001</ATTRIBUTE_DATA></STIG_DATA>
        <STIG_DATA><VULN_ATTRIBUTE>Rule_Title</VULN_ATTRIBUTE><ATTRIBUTE_DATA>Windows Server 2022 must use separate, NSA-approved (Type 1) cryptography.</ATTRIBUTE_DATA></STIG_DATA>
        <STIG_DATA><VULN_ATTRIBUTE>Vuln_Discuss</VULN_ATTRIBUTE><ATTRIBUTE_DATA>Approved algorithms should be used.</ATTRIBUTE_DATA></STIG_DATA>
        <STIG_DATA><VULN_ATTRIBUTE>Check_Content</VULN_ATTRIBUTE><ATTRIBUTE_DATA>Verify the setting is configured.</ATTRIBUTE_DATA></STIG_DATA>
        <STIG_DATA><VULN_ATTRIBUTE>Fix_Text</VULN_ATTRIBUTE><ATTRIBUTE_DATA>Configure the setting.</ATTRIBUTE_DATA></STIG_DATA>
        <STIG_DATA><VULN_ATTRIBUTE>Severity</VULN_ATTRIBUTE><ATTRIBUTE_DATA>high</ATTRIBUTE_DATA></STIG_DATA>
        <STATUS>Open</STATUS>
        <FINDING_DETAILS>Setting not configured.</FINDING_DETAILS>
        <COMMENTS></COMMENTS>
      </VULN>
    </iSTIG>
  </STIGS>
</CHECKLIST>"""


@pytest.fixture
def sample_xccdf_bytes():
    return b"""<?xml version="1.0" encoding="UTF-8"?>
<Benchmark xmlns="http://checklists.nist.gov/xccdf/1.2" id="Windows_Server_2022_STIG">
  <title>Windows Server 2022 Security Technical Implementation Guide</title>
  <version update="https://disa.mil">1</version>
  <Group id="V-254254">
    <Rule id="SV-254254r958364_rule" severity="high">
      <title>Windows Server 2022 must use separate cryptography.</title>
      <description>Approved algorithms should be used.</description>
      <version>WIN22-00-000001</version>
      <check>
        <check-content>Verify the setting is configured.</check-content>
      </check>
      <fixtext>Configure the setting.</fixtext>
    </Rule>
  </Group>
</Benchmark>"""


@pytest.fixture
def sample_nessus_bytes():
    return b"""<?xml version="1.0" encoding="UTF-8"?>
<NessusClientData_v2>
  <Report name="AutoSTIGs Test Scan">
    <ReportHost name="192.168.1.10">
      <ReportItem pluginID="21156" pluginName="Windows Compliance Check" pluginFamily="Policy Compliance" severity="3" port="0">
        <description>The system failed the compliance check.</description>
        <solution>Apply the required configuration.</solution>
        <plugin_output>Check failed: value mismatch.</plugin_output>
        <xref>STIG:SV-254254r958364_rule</xref>
      </ReportItem>
    </ReportHost>
  </Report>
</NessusClientData_v2>"""
