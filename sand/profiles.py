"""Makes stand-in provisioning profiles, signed with a one-off certificate. They only let the build finish:
the phone accepts the app after it is signed again with the owner's Apple ID. Usage: profiles.py <cert.pem> <key.pem> <folder>"""
import datetime
import os
import plistlib
import ssl
import subprocess
import sys

cert, key, folder = sys.argv[1:]
BUNDLE, TEAM = 'org.sandgram.ios', 'SANDGRAM00'
der = ssl.PEM_cert_to_DER_cert(open(cert).read())
os.makedirs(folder, exist_ok=True)
now = datetime.datetime.now()
entitlements = {
    'application-identifier': f'{TEAM}.{BUNDLE}',
    'com.apple.developer.team-identifier': TEAM,
    'com.apple.security.application-groups': [f'group.{BUNDLE}'],
    'keychain-access-groups': [f'{TEAM}.*'],
    'aps-environment': 'production',
    'get-task-allow': False,
}
plain = os.path.join(folder, 'plain.plist')
with open(plain, 'wb') as f:
    plistlib.dump({
        'AppIDName': 'Sandgram', 'Name': 'Sandgram', 'TeamName': 'Sandgram', 'Platform': ['iOS'],
        'ApplicationIdentifierPrefix': [TEAM], 'TeamIdentifier': [TEAM], 'IsXcodeManaged': False,
        'CreationDate': now - datetime.timedelta(days=1), 'ExpirationDate': now + datetime.timedelta(days=360),
        'TimeToLive': 360, 'UUID': '5a4d6772-616d-4000-8000-000000000001', 'Version': 1,
        'DeveloperCertificates': [der], 'Entitlements': entitlements}, f)
subprocess.check_call(['openssl', 'smime', '-sign', '-nodetach', '-binary', '-outform', 'der', '-signer', cert,
    '-inkey', key, '-in', plain, '-out', os.path.join(folder, 'Telegram.mobileprovision')])
os.remove(plain)
