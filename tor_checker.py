"""
Tor Checker - A tool to verify if an IP address is associated with the Tor network.

Uses Onionoo API for current status checks and ExoneraTor API for historical lookups.
Usage: python tor_checker.py -i <IP_ADDRESS> [-t <YYYY-MM-DD>]
BI_05112025
"""

import requests
import argparse
from datetime import datetime, timedelta

# using Onionoo API
def Onionoo(target_ip):
	url = "https://onionoo.torproject.org/details"
	res = requests.get(url, params ={"search": target_ip})
	tor_index = 0
	# check for request success
	try:
		res.raise_for_status()

		data = res.json()
		if data.get('relays') and len(data['relays']) > 0:
			relay_data = data['relays'][0]
			if str(relay_data['running']) == 'True':
				print (f'{target_ip} is a Tor relay, and currently online')
				tor_index = 1
			else:
				print (f'{target_ip} is a Tor relay, and currently offline')
				tor_index = 1
		elif len(data['bridges']) > 0:
			print (f'{target_ip} is a Tor bridge')
			tor_index = 1
		else:
			tor_index = 0

	except Exception as e:
		print(f'HTTP ERROR: {e}')	
	return tor_index

# Using exonerator API
def ExoneraTor(target_ip, target_timestamp):
	url = "https://metrics.torproject.org/exonerator.html"
	answer = 'Result is positive'
	res = requests.get(url, params={"ip":target_ip,
									"timestamp":target_timestamp,
									"lang":'en'})
	try:
		res.raise_for_status()
	except Exception as e:
		print(f'HTTP ERROR: {e}')
		return 0

	return 1 if res.text.find(answer) != -1 else 0

def main():
	parser = argparse.ArgumentParser(
		description= 'A tool that helps indicate if the IP is used by TOR')

	parser.add_argument(	'-i', '--ip',
							type=str,
							required=True,
							help= "Ipv4 X.X.X.X")

	today = datetime.now()
	yesterday = today - timedelta(days=1)
	day_before_yesterday = today - timedelta(days=2);

	parser.add_argument(	'-t', '--time',
							type=str,
							help= 'TimeStamp YYYY-MM-DD')
	res = 0
	args = parser.parse_args()
	if not (args.time is None):
		if args.time == str(today.date()) or args.time == str(yesterday.date()):
			print('Date parameter too recent, exiting!')
			return 0
		else:
			res = ExoneraTor(args.ip, args.time)
	else:
		res = Onionoo(args.ip)

	print(res)

if __name__ == '__main__':
	main()