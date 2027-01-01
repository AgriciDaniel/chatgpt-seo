"""Read dimensions from PNG, JPEG, GIF, WebP or AVIF headers without decoding or editing pixels."""

import argparse
import struct

from seo_io import read_bytes, run


def webp_header(data):
    """Layout: https://developers.google.com/speed/webp/docs/riff_container (read 2026-12-23)."""
    kind = data[12:16]
    if kind == b'VP8X' and len(data) >= 30:
        return (int.from_bytes(data[24:27], 'little') + 1, int.from_bytes(data[27:30], 'little') + 1,
                bool(data[20] & 0x10))
    if kind == b'VP8L' and len(data) >= 25 and data[20] == 0x2F:
        bits = int.from_bytes(data[21:25], 'little')
        return (bits & 0x3FFF) + 1, (bits >> 14 & 0x3FFF) + 1, bool(bits >> 28 & 1)
    if kind == b'VP8 ' and len(data) >= 30 and data[23:26] == b'\x9d\x01\x2a':
        width, height = struct.unpack('<HH', data[26:30])
        return width & 0x3FFF, height & 0x3FFF, False
    raise ValueError('Incomplete or invalid WebP dimension header')


def boxes(data, start, end):
    """Yield (type, payload start, payload end) for the ISO media boxes in a byte range."""
    while start < end:
        if start + 8 > end:
            raise ValueError('Truncated AVIF box')
        size, kind, header = int.from_bytes(data[start:start+4], 'big'), data[start+4:start+8], 8
        if size == 1:
            size, header = int.from_bytes(data[start+8:start+16], 'big'), 16
        elif size == 0:
            size = end - start
        if size < header or start + size > end:
            raise ValueError('Truncated AVIF box')
        yield kind, start + header, start + size
        start += size


def avif_header(data):
    """Return the primary item's size. Tiles, thumbnails and alpha items have sizes of their own."""
    def child(kind, start, end, minimum=0):
        found = next((box for box in boxes(data, start, end) if box[0] == kind), None)
        if not found or found[2] - found[1] < minimum:
            raise ValueError('AVIF primary image dimensions were not found')
        return found[1:]

    # child() stops at the first match, so pixel data after the meta box is not needed.
    start, end = child(b'meta', 0, len(data), 4)
    start += 4
    at, stop = child(b'pitm', start, end, 6)
    primary = int.from_bytes(data[at+4:min(stop, at + (6 if data[at] == 0 else 8))], 'big')
    start, end = child(b'iprp', start, end)
    properties = list(boxes(data, *child(b'ipco', start, end)))
    at, stop = child(b'ipma', start, end, 8)
    id_size, wide = (4 if data[at] else 2), data[at+3] & 1
    count, at = int.from_bytes(data[at+4:at+8], 'big'), at + 8
    size = None
    for _ in range(count):
        if at + id_size >= stop:
            raise ValueError('Truncated AVIF box')
        item, links, at = int.from_bytes(data[at:at+id_size], 'big'), data[at+id_size], at + id_size + 1
        for _ in range(links):
            if at + 1 + wide > stop:
                raise ValueError('Truncated AVIF box')
            index = int.from_bytes(data[at:at+1+wide], 'big') & (0x7FFF if wide else 0x7F)
            at += 1 + wide
            if item == primary and 0 < index <= len(properties):
                kind, first, last = properties[index-1]
                if kind == b'ispe' and last - first >= 12:
                    size = struct.unpack('>II', data[first+4:first+12])
    if not size:
        raise ValueError('AVIF primary image dimensions were not found')
    alpha = any(kind == b'auxC' and b'auxiliary:alpha' in data[first:last] for kind, first, last in properties)
    return size[0], size[1], alpha


def inspect_image(data):
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        if len(data) < 33 or data[12:16] != b'IHDR' or struct.unpack('>I', data[8:12])[0] != 13:
            raise ValueError('Incomplete or invalid PNG dimension header')
        width, height = struct.unpack('>II', data[16:24])
        fmt, alpha = 'PNG', data[25] in {4, 6}
    elif data.startswith((b'GIF87a', b'GIF89a')):
        if len(data) < 13:
            raise ValueError('Incomplete GIF dimension header')
        width, height = struct.unpack('<HH', data[6:10])
        fmt, alpha = 'GIF', None
    elif data.startswith(b'\xff\xd8'):
        position, dimensions = 2, None
        while position < len(data):
            if data[position] != 255:
                raise ValueError('Invalid JPEG marker stream before dimensions')
            while position < len(data) and data[position] == 255:
                position += 1
            if position >= len(data):
                break
            marker = data[position]
            position += 1
            if marker in {0xD9, 0xDA}:
                break
            if marker in {0x01, *range(0xD0, 0xD9)}:
                continue
            if position + 2 > len(data):
                break
            length = struct.unpack('>H', data[position:position+2])[0]
            if length < 2 or position + length > len(data):
                raise ValueError('Truncated JPEG segment')
            if marker in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}:
                if length < 8:
                    raise ValueError('Invalid JPEG frame header')
                height, width = struct.unpack('>HH', data[position+3:position+7])
                dimensions = width, height
                break
            position += length
        if not dimensions:
            raise ValueError('JPEG dimensions were not found')
        width, height = dimensions
        fmt, alpha = 'JPEG', False
    elif data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        fmt, (width, height, alpha) = 'WebP', webp_header(data)
    elif data[4:8] == b'ftyp' and (data[8:12] in {b'avif', b'avis'} or
                                  b'avif' in data[16:min(256, int.from_bytes(data[:4], 'big'))]):
        fmt, (width, height, alpha) = 'AVIF', avif_header(data)
    else:
        raise ValueError('Supported headers are PNG, JPEG, GIF, WebP and AVIF; use a host tool for other formats')
    if width <= 0 or height <= 0:
        raise ValueError('Image dimensions must be positive')
    return {'format_version': 1, 'evidence_level': 'supplied_binary_header',
            'format': fmt, 'bytes': len(data), 'width': width, 'height': height,
            'aspect_ratio': round(width / height, 6), 'alpha_channel_in_header': alpha,
            'limitations': ['Header inspection does not decode pixels or verify image integrity',
                            'AVIF size is read before any stored rotation or crop',
                            'An alpha channel does not prove pixels are transparent',
                            'No compression, resizing, visual, copyright or performance check was performed']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', help='Selected PNG/JPEG/GIF/WebP/AVIF file, up to 30 MiB')
    args = parser.parse_args()
    run(lambda: inspect_image(read_bytes(args.file, 30 * 1024 * 1024)))


if __name__ == '__main__':
    main()
