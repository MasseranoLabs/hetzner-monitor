#!/usr/bin/env python
from hcloud import Client
import os
from datetime import datetime, timezone, timedelta
import argparse


parser = argparse.ArgumentParser(description='Monitor Hetzner instances')
parser.add_argument('token',
                type=str,
                help='Hetzner token')
parser.add_argument('prefix',
                type=str,
                help='Check instances starting with this prefix')
parser.add_argument('days',
                type=int,
                nargs='?',
                default=2,
                help='Max days before triggering (default: 2)')
args = parser.parse_args()


def max_hours(name):
    hours = args.days * 24
    parts = name.split('-')
    if len(parts) >= 3 and parts[0] == args.prefix and parts[1].isdigit():
        images = int(parts[1])
        if images <= 150:
            hours = min(hours, 8)
        elif images <= 750:
            hours = min(hours, 16)
        elif images <= 1500:
            hours = min(hours, 24)
    return hours


client = Client(token=args.token)
for server in client.servers.get_all():
    name = server.data_model.name
    if not name.startswith(args.prefix):
        continue

    uptime = datetime.now(timezone.utc) - server.data_model.created
    limit = max_hours(name)

    if uptime > timedelta(hours=limit):
        print("%s (up for %.1f hours, max %s hours)" % (name, uptime.total_seconds() / 3600, limit))
        server.delete()
        print("Deleted")
