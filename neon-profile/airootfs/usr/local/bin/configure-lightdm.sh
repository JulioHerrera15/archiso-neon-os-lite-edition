#!/bin/bash
# Script para configurar LightDM con autologin

# Crear el usuario liveuser si no existe
if ! id liveuser >/dev/null 2>&1; then
    useradd -m -G wheel,audio,video,optical,storage,power,scanner,lp,network -s /bin/bash liveuser
    echo 'liveuser:' | chpasswd -e
fi

# Asegurar configuración de autologin
echo "Configurando autologin para liveuser..."

# Configurar en el archivo principal
sed -i '/^#autologin-user=/c\autologin-user=liveuser' /etc/lightdm/lightdm.conf || echo 'autologin-user=liveuser' >> /etc/lightdm/lightdm.conf
sed -i '/^#autologin-user-timeout=/c\autologin-user-timeout=0' /etc/lightdm/lightdm.conf || echo 'autologin-user-timeout=0' >> /etc/lightdm/lightdm.conf
sed -i '/^#greeter-session=/c\greeter-session=lightdm-gtk-greeter' /etc/lightdm/lightdm.conf || echo 'greeter-session=lightdm-gtk-greeter' >> /etc/lightdm/lightdm.conf
sed -i '/^#user-session=/c\user-session=xfce' /etc/lightdm/lightdm.conf || echo 'user-session=xfce' >> /etc/lightdm/lightdm.conf

# Crear configuración de override
mkdir -p /etc/lightdm/lightdm.conf.d
cat > /etc/lightdm/lightdm.conf.d/50-liveuser-autologin.conf << 'EOF'
[Seat:*]
autologin-user=liveuser
autologin-user-timeout=0
EOF

# Crear directorio home del usuario si no existe
if [ ! -d /home/liveuser ]; then
    mkdir -p /home/liveuser
    chown liveuser:liveuser /home/liveuser
fi

# Configurar sudo para liveuser
echo 'liveuser ALL=(ALL:ALL) NOPASSWD: ALL' > /etc/sudoers.d/g_liveuser
chmod 440 /etc/sudoers.d/g_liveuser

# Configurar variables de entorno para X11
cat > /home/liveuser/.xsessionrc << 'XEOF'
export XDG_SESSION_DESKTOP=xfce
export XDG_CURRENT_DESKTOP=XFCE
export DESKTOP_SESSION=xfce
XEOF
chown liveuser:liveuser /home/liveuser/.xsessionrc

# Crear configuración básica de XFCE para liveuser
mkdir -p /home/liveuser/.config/xfce4/xfconf/xfce-perchannel-xml
cat > /home/liveuser/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-session.xml << 'XFCEEOF'
<?xml version="1.0" encoding="UTF-8"?>

<channel name="xfce4-session" version="1.0">
  <property name="general" type="empty">
    <property name="FailsafeSessionName" type="string" value="Failsafe"/>
    <property name="SessionName" type="string" value="Default"/>
    <property name="SaveOnExit" type="bool" value="false"/>
  </property>
</channel>
XFCEEOF
chown -R liveuser:liveuser /home/liveuser/.config

# Configurar logging detallado para LightDM
mkdir -p /var/log/lightdm
touch /var/log/lightdm/lightdm.log
touch /var/log/lightdm/x-0-greeter.log
touch /var/log/lightdm/x-0.log
chmod 644 /var/log/lightdm/*.log

# Configurar logging en lightdm.conf
sed -i '/^#log-directory=/c\log-directory=/var/log/lightdm' /etc/lightdm/lightdm.conf || echo 'log-directory=/var/log/lightdm' >> /etc/lightdm/lightdm.conf

# Log de debug
echo "LightDM configurado con autologin para usuario: liveuser" >> /var/log/lightdm-config.log
echo "Configuración completada en: $(date)" >> /var/log/lightdm-config.log
echo "Sesión XFCE configurada: $(ls -la /usr/share/xsessions/ | grep xfce)" >> /var/log/lightdm-config.log
echo "Variables de entorno creadas en /home/liveuser/.xsessionrc" >> /var/log/lightdm-config.log

# Marcar como configurado
touch /var/lib/lightdm-configured
