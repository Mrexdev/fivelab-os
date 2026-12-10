#!/usr/bin/env python3
"""Read-only hardware discovery and conservative FiveLab OS profile generation."""
from __future__ import annotations
import argparse, json, os, platform, re, shutil, subprocess
from pathlib import Path


def run(cmd):
    try:
        return subprocess.run(cmd, text=True, capture_output=True, timeout=5, check=False).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def read(path, default=""):
    try:
        return Path(path).read_text().strip()
    except OSError:
        return default


def cpu_info():
    info = {}
    for line in read('/proc/cpuinfo').splitlines():
        if ':' in line:
            k, v = line.split(':', 1)
            if k.strip() in ('model name', 'vendor_id', 'cpu cores'):
                info.setdefault(k.strip(), v.strip())
    threads = os.cpu_count() or 1
    sockets = run(['bash', '-lc', "lscpu -p=Socket | grep -v '^#' | sort -u | wc -l"]) if shutil.which('lscpu') else '1'
    try: sockets = max(1, int(sockets))
    except ValueError: sockets = 1
    model = info.get('model name', platform.processor() or 'Unknown CPU')
    return {'model': model, 'vendor': info.get('vendor_id', 'unknown'), 'logical_threads': threads, 'sockets': sockets}


def motherboard_info():
    """Read motherboard, system and BIOS identifiers from Linux DMI sysfs."""
    base = Path('/sys/devices/virtual/dmi/id')
    return {
        'board_vendor': read(base / 'board_vendor', 'Unavailable'),
        'board_name': read(base / 'board_name', 'Unavailable'),
        'board_version': read(base / 'board_version', 'Unavailable'),
        'system_vendor': read(base / 'sys_vendor', 'Unavailable'),
        'system_product': read(base / 'product_name', 'Unavailable'),
        'bios_vendor': read(base / 'bios_vendor', 'Unavailable'),
        'bios_version': read(base / 'bios_version', 'Unavailable'),
        'bios_date': read(base / 'bios_date', 'Unavailable')
    }


def memory_info():
    total_kb = 0
    for line in read('/proc/meminfo').splitlines():
        if line.startswith('MemTotal:'):
            total_kb = int(line.split()[1]); break
    return {'total_gib': round(total_kb / 1024 / 1024, 1)}


def gpu_info():
    devices = []
    pci_names = {}
    if shutil.which('lspci'):
        for line in run(['lspci', '-D', '-nn']).splitlines():
            m = re.match(r'^([0-9a-fA-F:.]+)\s+(.*)$', line)
            if m:
                pci_names[m.group(1).lower()] = m.group(2)
    # PCI sysfs is available on Linux even when lspci is not installed.
    for p in Path('/sys/bus/pci/devices').glob('*/'):
        cls = read(p / 'class')
        if not cls.startswith('0x03'):
            continue
        vendor = read(p / 'vendor').lower()
        device = read(p / 'device').lower()
        name = {'0x10de': 'NVIDIA', '0x1002': 'AMD', '0x8086': 'Intel'}.get(vendor, 'Unknown')
        bdf = p.name.lower()
        devices.append({'vendor': name, 'pci_vendor': vendor, 'pci_device': device,
                        'description': pci_names.get(bdf, ''),
                        'driver': (p / 'driver').resolve().name if (p / 'driver').exists() else 'unbound'})
    if not devices and shutil.which('lspci'):
        for line in run(['lspci', '-D', '-nn']).splitlines():
            if re.search(r'VGA compatible controller|3D controller|Display controller', line, re.I):
                low = line.lower()
                vendor = 'NVIDIA' if 'nvidia' in low else 'AMD' if ('amd' in low or 'ati' in low) else 'Intel' if 'intel' in low else 'Unknown'
                devices.append({'vendor': vendor, 'description': line, 'driver': 'unknown'})
    return devices


def storage_info():
    result = []
    if shutil.which('lsblk'):
        raw = run(['lsblk', '-J', '-b', '-o', 'NAME,TYPE,SIZE,MODEL,TRAN,RO,MOUNTPOINTS'])
        try:
            def walk(nodes):
                for n in nodes:
                    if n.get('type') == 'disk':
                        result.append({k: n.get(k) for k in ('name','size','model','tran','ro')})
                    walk(n.get('children') or [])
            walk(json.loads(raw).get('blockdevices', []))
        except (ValueError, TypeError): pass
    return result


def network_info():
    names = []
    for p in Path('/sys/class/net').glob('*'):
        if p.name != 'lo': names.append(p.name)
    return names


def touchpad_info():
    """Find touchpads from Linux input sysfs without changing their state."""
    found = []
    for event in Path('/sys/class/input').glob('event*'):
        device = event / 'device'
        name = read(device / 'name')
        if not name:
            continue
        if not re.search(r'touchpad|trackpad', name, re.I):
            continue
        vendor = read(device / 'id/vendor', 'unknown')
        product = read(device / 'id/product', 'unknown')
        driver = 'unknown'
        try:
            resolved = device.resolve()
            for parent in (resolved, *resolved.parents):
                if (parent / 'driver').exists():
                    driver = (parent / 'driver').resolve().name
                    break
        except OSError:
            pass
        found.append({
            'name': name,
            'vendor_id': vendor,
            'product_id': product,
            'driver': driver,
            'event': event.name
        })
    return found


def recommend(gpus, ram_gib, threads):
    vendors = {g.get('vendor') for g in gpus}
    if 'NVIDIA' in vendors:
        # Bazzite's current image families distinguish modern open-module GPUs from legacy NVIDIA.
        # Do not infer exact driver generation from vendor ID alone; request confirmation if model is unknown.
        descriptions = ' '.join(g.get('description', '') for g in gpus).lower()
        modern_hint = any(x in descriptions for x in ('rtx', 'gtx 16', 'gtx 1650', 'gtx 1660'))
        image = 'ghcr.io/ublue-os/bazzite-nvidia-open:stable' if modern_hint else 'CHECK_IMAGE_PICKER'
        gpu_note = 'NVIDIA detected. Confirm exact GPU generation in Bazzite image picker before choosing nvidia-open vs legacy nvidia.'
    else:
        image = 'ghcr.io/ublue-os/bazzite:stable'
        gpu_note = 'No NVIDIA GPU detected; standard AMD/Intel desktop image is the initial candidate.'
    ram_tier = 'low' if ram_gib < 16 else 'standard' if ram_gib < 32 else 'high'
    return {
        'candidate_bazzite_image': image,
        'gpu_note': gpu_note,
        'gaming_profile': 'conservative' if ram_gib < 16 or threads < 8 else 'balanced' if ram_gib < 32 else 'high_headroom',
        'ram_tier': ram_tier,
        'suggested_game_library': 'separate_games_drive' if len(storage_info()) > 1 else 'system_drive_with_free_space_check',
        'requires_user_confirmation': True,
        'automatic_changes_allowed': False
    }


def collect():
    cpu, mem, board, gpus, disks, touchpads = cpu_info(), memory_info(), motherboard_info(), gpu_info(), storage_info(), touchpad_info()
    return {
        'schema_version': 1,
        'detected_at_utc': run(['date', '-u', '+%Y-%m-%dT%H:%M:%SZ']) or None,
        'system': {'architecture': platform.machine(), 'kernel': platform.release(), 'firmware': 'UEFI' if Path('/sys/firmware/efi').exists() else 'Legacy_or_unknown'},
        'cpu': cpu,
        'memory': mem,
        'motherboard': board,
        'gpus': gpus,
        'storage': disks,
        'network_interfaces': network_info(),
        'touchpads': touchpads,
        'recommendation': recommend(gpus, mem['total_gib'], cpu['logical_threads']),
        'safety': {'read_only_scan': True, 'will_not_partition_or_format': True, 'will_not_change_drivers_or_rebase': True}
    }


def main():
    ap = argparse.ArgumentParser(description='FiveLab OS read-only hardware detection')
    ap.add_argument('--output', help='Write JSON report to this path (otherwise stdout)')
    args = ap.parse_args()
    report = collect()
    rendered = json.dumps(report, indent=2, ensure_ascii=False) + '\n'
    if args.output:
        Path(args.output).write_text(rendered)
    else:
        print(rendered, end='')

if __name__ == '__main__': main()
