"""Change le film enregistré par le navigateur en MP4 classique.

Le navigateur écrit un MP4 « fragmenté » : l'image est rangée par petits paquets, et le fichier ne dit pas
sa durée. Certains téléphones le lisent mal. Ce script range les mêmes images, sans les réencoder, dans un MP4
classique : la table des images est écrite au début, la durée est connue, on peut avancer et reculer.

Usage : python site/outils/film_classique.py <film brut> <film de sortie>
"""
import struct
import sys

CONTENEURS = {b"moov", b"trak", b"mdia", b"minf", b"stbl", b"moof", b"traf", b"mvex"}


def boites(octets, debut, fin):
    """Parcourt les boîtes d'un MP4 : (nom, début du contenu, fin de la boîte)."""
    p = debut
    while p + 8 <= fin:
        taille, nom = struct.unpack(">I4s", octets[p:p + 8])
        entete = 8
        if taille == 1:
            taille, entete = struct.unpack(">Q", octets[p + 8:p + 16])[0], 16
        elif taille == 0:
            taille = fin - p
        yield nom, p + entete, p + taille
        p += taille


def trouver(octets, debut, fin, chemin):
    """La première boîte qui suit ce chemin, par exemple moov/trak/mdia."""
    for nom, a, b in boites(octets, debut, fin):
        if nom == chemin[0]:
            return (a, b) if len(chemin) == 1 else trouver(octets, a, b, chemin[1:])
    return None


def boite(nom, contenu):
    return struct.pack(">I4s", len(contenu) + 8, nom) + contenu


def pleine(nom, contenu, version=0, drapeaux=0):
    return boite(nom, struct.pack(">I", version << 24 | drapeaux) + contenu)


def lire_images(d):
    """Lit chaque paquet et rend la liste des images : (position, taille, durée, image clé, décalage d'affichage)."""
    trex = trouver(d, 0, len(d), [b"moov", b"mvex", b"trex"])
    _, _, duree_defaut, taille_defaut, drapeaux_defaut = struct.unpack(">IIIII", d[trex[0] + 4:trex[0] + 24])
    images, paquets = [], []
    for nom, a, b in boites(d, 0, len(d)):
        if nom != b"moof":
            continue
        debut_moof = a - 8
        for nom2, a2, b2 in boites(d, a, b):
            if nom2 != b"traf":
                continue
            base, duree, taille, drapeaux = debut_moof, duree_defaut, taille_defaut, drapeaux_defaut
            for nom3, a3, b3 in boites(d, a2, b2):
                if nom3 == b"tfhd":
                    f = struct.unpack(">I", d[a3:a3 + 4])[0] & 0xFFFFFF
                    p = a3 + 8
                    if f & 0x1:
                        base = struct.unpack(">Q", d[p:p + 8])[0]; p += 8
                    if f & 0x2:
                        p += 4
                    if f & 0x8:
                        duree = struct.unpack(">I", d[p:p + 4])[0]; p += 4
                    if f & 0x10:
                        taille = struct.unpack(">I", d[p:p + 4])[0]; p += 4
                    if f & 0x20:
                        drapeaux = struct.unpack(">I", d[p:p + 4])[0]; p += 4
                elif nom3 == b"trun":
                    vf = struct.unpack(">I", d[a3:a3 + 4])[0]
                    version, f = vf >> 24, vf & 0xFFFFFF
                    nombre = struct.unpack(">I", d[a3 + 4:a3 + 8])[0]
                    p, position, premier = a3 + 8, base, None
                    if f & 0x1:
                        position = base + struct.unpack(">i", d[p:p + 4])[0]; p += 4
                    if f & 0x4:
                        premier = struct.unpack(">I", d[p:p + 4])[0]; p += 4
                    paquets.append(nombre)
                    for i in range(nombre):
                        du, ta, dr, decalage = duree, taille, drapeaux, 0
                        if f & 0x100:
                            du = struct.unpack(">I", d[p:p + 4])[0]; p += 4
                        if f & 0x200:
                            ta = struct.unpack(">I", d[p:p + 4])[0]; p += 4
                        if f & 0x400:
                            dr = struct.unpack(">I", d[p:p + 4])[0]; p += 4
                        if f & 0x800:
                            decalage = struct.unpack(">i" if version else ">I", d[p:p + 4])[0]; p += 4
                        if i == 0 and premier is not None:
                            dr = premier
                        images.append((position, ta, du, not dr & 0x10000, decalage))
                        position += ta
    return images, paquets


def par_series(valeurs):
    """[5, 5, 5, 7] devient [(3, 5), (1, 7)] : c'est ainsi que le MP4 note les durées."""
    series = []
    for v in valeurs:
        if series and series[-1][1] == v:
            series[-1][0] += 1
        else:
            series.append([1, v])
    return series


def avec_duree(d, zone, duree, decalage_v0, decalage_v1):
    """Recopie une boîte d'en-tête (mvhd, tkhd, mdhd) en y écrivant la durée."""
    contenu = bytearray(d[zone[0]:zone[1]])
    if contenu[0] == 0:
        struct.pack_into(">I", contenu, decalage_v0, duree)
    else:
        struct.pack_into(">Q", contenu, decalage_v1, duree)
    return bytes(contenu)


def echelle(d, zone):
    return struct.unpack(">I", d[zone[0] + (12 if d[zone[0]] == 0 else 20):][:4])[0]


def convertir(source, sortie):
    d = open(source, "rb").read()
    images, paquets = lire_images(d)
    if not images:
        raise SystemExit("Aucune image trouvée : ce film n'est pas un MP4 fragmenté.")
    fin = len(d)
    mvhd = trouver(d, 0, fin, [b"moov", b"mvhd"])
    tkhd = trouver(d, 0, fin, [b"moov", b"trak", b"tkhd"])
    mdia = [b"moov", b"trak", b"mdia"]
    mdhd, hdlr = trouver(d, 0, fin, mdia + [b"mdhd"]), trouver(d, 0, fin, mdia + [b"hdlr"])
    vmhd, dinf = trouver(d, 0, fin, mdia + [b"minf", b"vmhd"]), trouver(d, 0, fin, mdia + [b"minf", b"dinf"])
    stsd = trouver(d, 0, fin, mdia + [b"minf", b"stbl", b"stsd"])

    duree_media = sum(i[2] for i in images)
    duree_film = round(duree_media * echelle(d, mvhd) / echelle(d, mdhd))

    stts = par_series([i[2] for i in images])
    cles = [n + 1 for n, i in enumerate(images) if i[3]]
    ctts = par_series([i[4] for i in images])
    stsc = [(n + 1, nombre) for n, nombre in enumerate(paquets) if n == 0 or nombre != paquets[n - 1]]

    def table(positions):
        t = [pleine(b"stsd", d[stsd[0] + 4:stsd[1]]),
             pleine(b"stts", struct.pack(">I", len(stts)) + b"".join(struct.pack(">II", n, v) for n, v in stts)),
             pleine(b"stss", struct.pack(">I", len(cles)) + b"".join(struct.pack(">I", c) for c in cles))]
        if any(v for _, v in ctts):
            t.append(pleine(b"ctts", struct.pack(">I", len(ctts)) + b"".join(struct.pack(">Ii", n, v) for n, v in ctts), version=1))
        t += [pleine(b"stsc", struct.pack(">I", len(stsc)) + b"".join(struct.pack(">III", premier, n, 1) for premier, n in stsc)),
              pleine(b"stsz", struct.pack(">II", 0, len(images)) + b"".join(struct.pack(">I", i[1]) for i in images)),
              pleine(b"stco", struct.pack(">I", len(positions)) + b"".join(struct.pack(">I", p) for p in positions))]
        return boite(b"stbl", b"".join(t))

    def moov(positions):
        minf = boite(b"minf", boite(b"vmhd", d[vmhd[0]:vmhd[1]]) + boite(b"dinf", d[dinf[0]:dinf[1]]) + table(positions))
        media = boite(b"mdia", boite(b"mdhd", avec_duree(d, mdhd, duree_media, 16, 24)) + boite(b"hdlr", d[hdlr[0]:hdlr[1]]) + minf)
        piste = boite(b"trak", boite(b"tkhd", avec_duree(d, tkhd, duree_film, 20, 28)) + media)
        return boite(b"moov", boite(b"mvhd", avec_duree(d, mvhd, duree_film, 16, 24)) + piste)

    ftyp = boite(b"ftyp", b"isom" + struct.pack(">I", 512) + b"isomiso2avc1mp41")
    # La table est écrite avant les images. Sa taille ne dépend pas des positions : on la calcule une fois à vide.
    debut_images = len(ftyp) + len(moov([0] * len(paquets))) + 8
    positions, p, n = [], debut_images, 0
    for nombre in paquets:
        positions.append(p)
        p += sum(i[1] for i in images[n:n + nombre])
        n += nombre
    donnees = b"".join(d[i[0]:i[0] + i[1]] for i in images)
    with open(sortie, "wb") as f:
        f.write(ftyp + moov(positions) + boite(b"mdat", donnees))
    secondes = duree_media / echelle(d, mdhd)
    print(f"{len(images)} images, {secondes:.1f} s, {len(cles)} images clés, {(len(donnees) + debut_images) / 1e6:.1f} Mo : {sortie}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    convertir(sys.argv[1], sys.argv[2])
