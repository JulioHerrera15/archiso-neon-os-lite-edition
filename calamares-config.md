# Cómo incluir Calamares en neon OS ISO

## Opción 1: Usar Chaotic-AUR (RECOMENDADO)

### 1. Añadir Chaotic-AUR a pacman.conf

En `/home/neon/archiso-neon/neon-profile/pacman.conf`, añade AL FINAL:

```ini
[chaotic-aur]
Include = /etc/pacman.d/chaotic-mirrorlist
```

### 2. Crear archivo de mirrorlist

```bash
mkdir -p /home/neon/archiso-neon/neon-profile/airootfs/etc/pacman.d

cat > /home/neon/archiso-neon/neon-profile/airootfs/etc/pacman.d/chaotic-mirrorlist <<'EOF'
Server = https://cdn-mirror.chaotic.cx/$repo/$arch
Server = https://mirror.quantum-mirror.hu/mirrors/pub/chaotic-aur/$repo/$arch
EOF
```

### 3. Importar llaves en customize_airootfs.sh

Añade DESPUÉS de `set -e -u` y ANTES de `# Locales y zona horaria`:

```bash
# Importar llave de Chaotic-AUR
pacman-key --recv-key 3056513887B78AEB --keyserver keyserver.ubuntu.com
pacman-key --lsign-key 3056513887B78AEB
pacman -U --noconfirm 'https://cdn-mirror.chaotic.cx/chaotic-aur/chaotic-keyring.pkg.tar.zst'
pacman -U --noconfirm 'https://cdn-mirror.chaotic.cx/chaotic-aur/chaotic-mirrorlist.pkg.tar.zst'
```

### 4. Añadir Calamares a packages.x86_64

```plaintext
# Instalador gráfico
calamares
```

### 5. Copiar configuración de tu ISO vieja

```bash
# Copiar configuración de Calamares
sudo cp -r /home/neon/old-airootfs/etc/calamares /home/neon/archiso-neon/neon-profile/airootfs/etc/

# Copiar autostart (para que se inicie automáticamente)
sudo mkdir -p /home/neon/archiso-neon/neon-profile/airootfs/etc/xdg/autostart
sudo cp /home/neon/old-airootfs/etc/xdg/autostart/calamares.desktop \
   /home/neon/archiso-neon/neon-profile/airootfs/etc/xdg/autostart/
```

---

## Opción 2: Compilar y usar repositorio local

### 1. Compilar Calamares

```bash
# Instalar yay
cd /tmp
git clone https://aur.archlinux.org/yay.git
cd yay
makepkg -si

# Compilar Calamares
yay -S calamares
```

### 2. Crear repositorio local

```bash
# Crear directorio
mkdir -p /home/neon/archiso-neon/local-repo

# Copiar paquetes
cp /var/cache/pacman/pkg/calamares-*.pkg.tar.zst /home/neon/archiso-neon/local-repo/
cp /var/cache/pacman/pkg/ckbcomp-*.pkg.tar.zst /home/neon/archiso-neon/local-repo/ 2>/dev/null || true
cp /var/cache/pacman/pkg/mkinitcpio-openswap-*.pkg.tar.zst /home/neon/archiso-neon/local-repo/ 2>/dev/null || true

# Crear base de datos
repo-add /home/neon/archiso-neon/local-repo/custom.db.tar.gz /home/neon/archiso-neon/local-repo/*.pkg.tar.zst
```

### 3. Añadir repositorio a pacman.conf

```ini
[custom]
SigLevel = Optional TrustAll
Server = file:///home/neon/archiso-neon/local-repo
```

### 4. Añadir a packages.x86_64

```plaintext
calamares
```

### 5. Copiar configuración (igual que Opción 1)

---

## Notas

- **Chaotic-AUR es más fácil** y usado por distros como Garuda y EndeavourOS
- La configuración de tu ISO vieja ya está personalizada
- Calamares se iniciará automáticamente con el autostart