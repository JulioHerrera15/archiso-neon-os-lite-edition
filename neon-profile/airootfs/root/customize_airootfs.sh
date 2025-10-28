#!/usr/bin/env bash
set -e -u

# Locales y zona horaria
sed -i 's/^#en_US.UTF-8/en_US.UTF-8/' /etc/locale.gen
locale-gen
ln -sf /usr/share/zoneinfo/UTC /etc/localtime

# Servicios
systemctl enable dbus
systemctl enable NetworkManager
systemctl enable sshd
systemctl set-default graphical.target

# Grupos
groupadd -r autologin || true

# Usuario (sin contraseña, como en tu ISO vieja)
useradd -m -G wheel,audio,video,storage,autologin -s /bin/bash user
passwd -d user

# Sudoers
echo "%wheel ALL=(ALL) NOPASSWD: ALL" > /etc/sudoers.d/wheel
chmod 0440 /etc/sudoers.d/wheel

# Configurar SDDM
mkdir -p /etc/sddm.conf.d

cat > /etc/sddm.conf.d/default.conf <<'EOF'
[Autologin]
User=user
Session=xfce.desktop

[General]
Numlock=on

[Theme]
Current=breeze

[X11]
MinimumVT=1
ServerArguments=-nolisten tcp
EOF

systemctl enable sddm.service

# Plymouth
echo "Configurando Plymouth..."
plymouth-set-default-theme neonos || true
sed -i 's/^HOOKS=.*/HOOKS=(base udev autodetect microcode modconf kms keyboard keymap consolefont plymouth block filesystems fsck)/' /etc/mkinitcpio.conf

# Configurar neon Config Center - CREAR SYMLINK
if [ -f /opt/neon-config-center/bin/neon-os-config-center ]; then
    echo "Configurando neon Config Center..."
    chmod +x /opt/neon-config-center/bin/neon-os-config-center
    ln -sf /opt/neon-config-center/bin/neon-os-config-center /usr/bin/neon-os-config-center
    echo "Symlink creado: /usr/bin/neon-os-config-center -> /opt/neon-config-center/bin/neon-os-config-center"
else
    echo "ADVERTENCIA: No se encontró el binario de neon Config Center"
fi

# Copiar configuración de temas y XFCE desde /etc/skel
cp -r /etc/skel/.config /home/user/ 2>/dev/null || true
cp -r /etc/skel/.themes /home/user/ 2>/dev/null || true
cp -r /etc/skel/.local /home/user/ 2>/dev/null || true

# Copiar Desktop y Escritorio
if [ -d /etc/skel/Desktop ]; then
    cp -r /etc/skel/Desktop /home/user/
fi

if [ -d /etc/skel/Escritorio ]; then
    cp -r /etc/skel/Escritorio /home/user/
fi

# Crear directorios
mkdir -p /home/user/Desktop /home/user/Escritorio

# Crear directorios de papelera
mkdir -p /home/user/.local/share/Trash/{files,info,expunged}
chmod 700 /home/user/.local/share/Trash

chmod +x /usr/share/applications/calamares.desktop
cp /usr/share/applications/calamares.desktop /home/user/Desktop/
cp /usr/share/applications/calamares.desktop /home/user/Escritorio/
chmod +x /home/user/Desktop/calamares.desktop
chmod +x /home/user/Escritorio/calamares.desktop

# Copiar acceso directo de neon Config Center
if [ -f /opt/neon-config-center/neon-os-config-center.desktop ]; then
    echo "Copiando neon Config Center al escritorio..."
    cp /opt/neon-config-center/neon-os-config-center.desktop /home/user/Desktop/
    cp /opt/neon-config-center/neon-os-config-center.desktop /home/user/Escritorio/
    chmod +x /home/user/Desktop/neon-os-config-center.desktop
    chmod +x /home/user/Escritorio/neon-os-config-center.desktop
else
    echo "ADVERTENCIA: No se encontró neon-os-config-center.desktop en /opt"
fi

# Asegurar permisos
chown -R user:user /home/user
chmod +x /usr/bin/calamares
chmod +x /usr/local/bin/calamares-launcher

echo "Setup complete"