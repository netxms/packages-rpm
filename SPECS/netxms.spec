# vim: ts=3 sw=3 expandtab
Summary:       NetXMS umbrella package
Name:          netxms
Version:       7.1.0
Release:       1%{?dist}
License:       GPL
URL:           https://netxms.org
Group:         Admin
Source0:       %{name}-%{version}.tar.gz

Source100:     netxms-server.service
Source101:     netxms-agent.service
Source102:     netxms-reporting.service

Source200:     netxmsd.conf
Source201:     nxagentd.conf
Source202:     nxsagent.desktop

Requires:      systemd

BuildRequires: gcc-c++
BuildRequires: make
BuildRequires: maven
BuildRequires: chrpath
BuildRequires: perl

BuildRequires: expat-devel
BuildRequires: jansson-devel
BuildRequires: (java-25-openjdk-devel or java-21-openjdk-devel or java-17-openjdk-devel or java-11-openjdk-devel)
BuildRequires: jq-devel
BuildRequires: libargon2-devel
BuildRequires: libcurl-devel
BuildRequires: libmicrohttpd-devel
BuildRequires: libpng-devel
BuildRequires: libssh-devel
BuildRequires: libX11-devel
BuildRequires: libXext-devel
%if 0%{?rhel} < 10
BuildRequires: libstrophe-devel
%endif
BuildRequires: libvirt-devel
BuildRequires: lm_sensors-devel
BuildRequires: mongo-c-driver-devel
BuildRequires: mosquitto-devel
BuildRequires: openldap-devel
BuildRequires: openssl-devel
%if 0%{?fedora} == 41
BuildRequires: openssl-devel-engine
%endif
BuildRequires: (pcre2-devel or pcre-devel)
%if 0%{?rhel} >= 10 || 0%{?fedora}
BuildRequires: protobuf-devel
%endif
BuildRequires: readline-devel
BuildRequires: systemd-devel
BuildRequires: zeromq-devel
BuildRequires: zlib-devel

%if 0%{?fedora} < 43
BuildRequires: (oracle-instantclient-devel or oracle-instantclient19.10-devel)
%endif
BuildRequires: mariadb-connector-c-devel
BuildRequires: postgresql-devel
BuildRequires: sqlite-devel
BuildRequires: unixODBC-devel

BuildRequires: libnxmodbus-devel = 3.1.10-5%{?dist}

%description

%prep
%setup -q

%build
if [ -a /m2-repo ]; then
   rm -rf /m2-repo/org/netxms
   export MAVEN_OPTS='-Dmaven.repo.local=/m2-repo'
fi

[ -r /usr/include/oracle/19.10/client64 ] && export ORACLE_CPPFLAGS=-I/usr/include/oracle/19.10/client64 ORACLE_LDFLAGS=-L/usr/lib/oracle/19.10/client64/lib
[ -r /usr/include/oracle/19.16/client64 ] && export ORACLE_CPPFLAGS=-I/usr/include/oracle/19.16/client64 ORACLE_LDFLAGS=-L/usr/lib/oracle/19.16/client64/lib
[ -r /usr/include/oracle/21/client64 ] && export ORACLE_CPPFLAGS=-I/usr/include/oracle/21/client64 ORACLE_LDFLAGS=-L/usr/lib/oracle/21/client64/lib

%configure \
   --enable-release-build \
   --disable-mib-compilation \
   --with-server \
   --with-agent \
   --with-client \
   --with-sqlite \
   --with-pgsql \
   --with-odbc \
   --enable-unicode \
   --with-jdk=/usr/lib/jvm/java \
   --without-gui-client \
   --with-vmgr \
   --with-libjq \
   --with-mariadb \
   --with-mariadb-compat-headers \
%if 0%{?rhel} >= 10 || 0%{?fedora}
   --with-otel \
%endif
   --with-zeromq \
%if 0%{?fedora} < 43
   --with-oracle \
%endif
   --with-mongodb

#sed -i 's|^hardcode_libdir_flag_spec=.*|hardcode_libdir_flag_spec=""|g' libtool
#sed -i 's|^runpath_var=LD_RUN_PATH|runpath_var=DIE_RPATH_DIE|g' libtool

[ -e /usr/lib/jvm/java-11 ] && export JAVA_HOME=/usr/lib/jvm/java-11
[ -e /usr/lib/jvm/java-17 ] && export JAVA_HOME=/usr/lib/jvm/java-17
[ -e /usr/lib/jvm/java-21 ] && export JAVA_HOME=/usr/lib/jvm/java-21
[ -e /usr/lib/jvm/java-25 ] && export JAVA_HOME=/usr/lib/jvm/java-25

export MAVEN_OPTS="$MAVEN_OPTS -Dorg.slf4j.simpleLogger.log.org.apache.maven.cli.transfer.Slf4jMavenTransferListener=warn"

cp build/netxms-build-tag.properties src/java-common/netxms-base/src/main/resources/
mvn -B -f src/pom.xml versions:set -DnewVersion=$(grep NETXMS_VERSION= build/netxms-build-tag.properties | cut -d = -f 2) -DprocessAllModules=true
mvn -B -f src/client/nxmc/java/pom.xml versions:set -DnewVersion=$(grep NETXMS_VERSION= build/netxms-build-tag.properties | cut -d = -f 2)
mvn -B -f src/pom.xml install -Dmaven.test.skip=true -Dmaven.javadoc.skip=true

make %{?_smp_mflags}

%install
[ -a /m2-repo ] && export MAVEN_OPTS='-Dmaven.repo.local=/m2-repo'

rm -rf %{buildroot}

%make_install

install -m755 -d %{buildroot}%{_unitdir}
install -m755 -d %{buildroot}%{_sysconfdir}

install -m644 %{SOURCE100} %{buildroot}%{_unitdir}/netxms-server.service
install -m644 %{SOURCE101} %{buildroot}%{_unitdir}/netxms-agent.service
install -m644 %{SOURCE102} %{buildroot}%{_unitdir}/netxms-reporting.service

install -p -m644 %{SOURCE200} %{buildroot}%{_sysconfdir}/netxmsd.conf
install -p -m644 %{SOURCE201} %{buildroot}%{_sysconfdir}/nxagentd.conf

install -m755 -d %{buildroot}%{_sysconfdir}/xdg/autostart
install -p -m644 %{SOURCE202} %{buildroot}%{_sysconfdir}/xdg/autostart/nxsagent.desktop

pushd %{buildroot}%{_libdir}/netxms
   ln -s mysql.nsm mariadb.nsm
popd

#rm -f %{buildroot}%{_libdir}/*.la

# remove rpath from binaries
chrpath --delete %{buildroot}%{_bindir}/nddload
chrpath --delete %{buildroot}%{_bindir}/netxmsd
chrpath --delete %{buildroot}%{_bindir}/nxaction
chrpath --delete %{buildroot}%{_bindir}/nxadm
chrpath --delete %{buildroot}%{_bindir}/nxaevent
chrpath --delete %{buildroot}%{_bindir}/nxagentd
chrpath --delete %{buildroot}%{_bindir}/nxalarm
chrpath --delete %{buildroot}%{_bindir}/nxap
chrpath --delete %{buildroot}%{_bindir}/nxapush
chrpath --delete %{buildroot}%{_bindir}/nxbacnet
chrpath --delete %{buildroot}%{_bindir}/nxbundle
chrpath --delete %{buildroot}%{_bindir}/nxcsum
chrpath --delete %{buildroot}%{_bindir}/nxdbmgr
chrpath --delete %{buildroot}%{_bindir}/nxdevcfg
chrpath --delete %{buildroot}%{_bindir}/nxdownload
chrpath --delete %{buildroot}%{_bindir}/nxencpasswd
chrpath --delete %{buildroot}%{_bindir}/nxethernetip
chrpath --delete %{buildroot}%{_bindir}/nxevent
chrpath --delete %{buildroot}%{_bindir}/nxgenguid
chrpath --delete %{buildroot}%{_bindir}/nxget
chrpath --delete %{buildroot}%{_bindir}/nxhwid
chrpath --delete %{buildroot}%{_bindir}/nxlptest
chrpath --delete %{buildroot}%{_bindir}/nxmibc
chrpath --delete %{buildroot}%{_bindir}/nxmibdump
chrpath --delete %{buildroot}%{_bindir}/nxminfo
chrpath --delete %{buildroot}%{_bindir}/nxnotify
chrpath --delete %{buildroot}%{_bindir}/nxping
chrpath --delete %{buildroot}%{_bindir}/nxpush
chrpath --delete %{buildroot}%{_bindir}/nxsagent
chrpath --delete %{buildroot}%{_bindir}/nxscript
chrpath --delete %{buildroot}%{_bindir}/nxshell
chrpath --delete %{buildroot}%{_bindir}/nxsnmpget
chrpath --delete %{buildroot}%{_bindir}/nxsnmpset
chrpath --delete %{buildroot}%{_bindir}/nxsnmpwalk
chrpath --delete %{buildroot}%{_bindir}/nxtftp
chrpath --delete %{buildroot}%{_bindir}/nxupload
chrpath --delete %{buildroot}%{_bindir}/nxwsget

# remove rpath from libs
chrpath --delete %{buildroot}%{_libdir}/lib*.so*
chrpath --delete %{buildroot}%{_libdir}/netxms/*.nxm %{buildroot}%{_libdir}/netxms/*.nsm
chrpath --delete %{buildroot}%{_libdir}/netxms/dbdrv/*.ddr
chrpath --delete %{buildroot}%{_libdir}/netxms/ncdrv/*.ncd
chrpath --delete %{buildroot}%{_libdir}/netxms/ndd/*.ndd
chrpath --delete %{buildroot}%{_libdir}/netxms/pdsdrv/*.pdsd

%files

%exclude %{_bindir}/*-asan
%exclude %{_bindir}/nddload
%exclude %{_bindir}/nx-run-asan-binary
%exclude %{_bindir}/nxdevcfg
%exclude %{_bindir}/nxdevcfg
%exclude %{_datadir}/netxms/lsan-suppressions.txt
%exclude %{_includedir}/netxms-build-tag.h
%exclude %{_libdir}/*.la
%exclude %{_libdir}/*.so
%exclude %{_libdir}/netxms/ncdrv/mqtt.ncd

%doc

### netxms-base
%package base
Summary: Common NetXMS libraries and tools

%description base
This package provides various netxms libraries and tools which are
shared between other packages.

%files base
%{_bindir}/nx-collect-server-diag
%{_bindir}/nxcsum
%{_bindir}/nxencpasswd
%{_bindir}/nxgenguid
%{_bindir}/nxping
%{_libdir}/libethernetip.so.*
%{_libdir}/libnetxms.so.*
%{_libdir}/libnxbacnet.so.*
%{_libdir}/libnxclient.so.*
%{_libdir}/libnxdb.so.*
%{_libdir}/libnxnetconf.so.*
%{_libdir}/libnxsnmp.so.*


### netxms-agent
%package agent
Summary: NetXMS agent and extensions (subagents)
Requires(post): systemd
Requires(preun): systemd
Requires(postun): systemd
Requires(post): systemd
Requires: netxms-dbdrv-sqlite3 = %{version}-%{release}

%description agent
This package provides agent and agent-related diagnostic and integration tools.
Most of the subagents which does not require additional dependences are included as well.

%pre agent

%post agent
%systemd_post netxms-agent.service

%preun agent
%systemd_preun netxms-agent.service

%postun agent
%systemd_postun netxms-agent.service

%files agent
%config(noreplace) %{_sysconfdir}/nxagentd.conf
%{_bindir}/nxaevent
%{_bindir}/nxagentd
%{_bindir}/nxagentd-generate-tunnel-config
%{_bindir}/nxapush
%{_bindir}/nxhwid
%{_bindir}/nxlptest
%{_bindir}/nxtftp
%{_libdir}/libnxagent.so.*
%{_libdir}/libnxlp.so.*
%{_libdir}/libnxsde.so.*
%{_libdir}/netxms/aifileops.nsm
%{_libdir}/netxms/bind9.nsm
%{_libdir}/netxms/dbquery.nsm
%{_libdir}/netxms/devemu.nsm
%{_libdir}/netxms/dnsmasq.nsm
%{_libdir}/netxms/ds18x20.nsm
%{_libdir}/netxms/entsoe.nsm
%{_libdir}/netxms/filemgr.nsm
%{_libdir}/netxms/gps.nsm
%{_libdir}/netxms/kea.nsm
%{_libdir}/netxms/linux.nsm
%{_libdir}/netxms/lmsensors.nsm
%{_libdir}/netxms/logwatch.nsm
%{_libdir}/netxms/netconf.nsm
%{_libdir}/netxms/netsvc.nsm
%{_libdir}/netxms/ping.nsm
%{_libdir}/netxms/sms.nsm
%{_libdir}/netxms/ssh.nsm
%{_libdir}/netxms/ups.nsm
%{_libdir}/netxms/weather.nsm
%{_datadir}/netxms/extensions/
%{_unitdir}/netxms-agent.service


### netxms-agent-asterisk
%package agent-asterisk
Summary: Agent extension (subagent) for monitoring Asterisk

%description agent-asterisk
This package allows you to collect health metrics and statistics from Asterisk instance.

%files agent-asterisk
%{_libdir}/netxms/asterisk.nsm


### netxms-agent-mssql
%package agent-mssql
Summary: Agent extension (subagent) for monitoring Microsoft SQL Server
Requires: netxms-dbdrv-odbc = %{version}-%{release}

%description agent-mssql
This package extends agent to collect health metrics and statistics from one or more Microsoft SQL Server instances.

%files agent-mssql
%{_libdir}/netxms/mssql.nsm


### netxms-java-base
%package java-base
Summary: Common java libraries used by the NetXMS components
Requires: (java-25-openjdk-headless or java-21-openjdk-headless or java-17-openjdk-headless or java-11-openjdk-headless)

%description java-base
This package provides java libraries which are shared by various components
like netxms-reporting and java subagent (netxms-agent-java)

%files java-base
%{_libdir}/libnxjava.so.*
%{_libdir}/netxms/java/commons-codec-*.jar
%{_libdir}/netxms/java/commons-collections4-*.jar
%{_libdir}/netxms/java/commons-compiler-*.jar
%{_libdir}/netxms/java/commons-io-*.jar
%{_libdir}/netxms/java/commons-lang3-*.jar
%{_libdir}/netxms/java/commons-math3-*.jar
%{_libdir}/netxms/java/gson-*.jar
%{_libdir}/netxms/java/janino-*.jar
%{_libdir}/netxms/java/log4j-api-*.jar
%{_libdir}/netxms/java/logback-classic-*.jar
%{_libdir}/netxms/java/logback-core-*.jar
%{_libdir}/netxms/java/netxms-base-*.jar
%{_libdir}/netxms/java/netxms-client-*.jar
%{_libdir}/netxms/java/netxms-java-bridge-*.jar
%{_libdir}/netxms/java/poi-*.jar
%{_libdir}/netxms/java/simple-xml-safe-*.jar
%{_libdir}/netxms/java/slf4j-api-*.jar
%{_libdir}/netxms/java/SparseBitSet-*.jar


### netxms-agent-java
%package agent-java
Summary: Agent extension (subagent) for running java-based monitoring providers
Requires: netxms-java-base = %{version}-%{release}

%description agent-java
This pacakge provides bridge to java monitoring plugins like JMX or OPCUA.

%files agent-java
%{_libdir}/netxms/java.nsm
%{_libdir}/netxms/java/jmx.jar
%{_libdir}/netxms/java/netxms-agent-*.jar
%{_libdir}/netxms/java/ubntlw.jar
%{_libdir}/netxms/java/opcua.jar


### netxms-agent-oracle
%if 0%{?fedora} < 43

%package agent-oracle
Summary: Agent extension (subagent) for monitoring Oracle databases
Requires: netxms-dbdrv-oracle = %{version}-%{release}

%description agent-oracle
This package extends agent to collect health metrics and statistics from one of more Oracle instances.

%files agent-oracle
%{_libdir}/netxms/oracle.nsm

%endif

### netxms-agent-mariadb
%package agent-mariadb
Summary: Agent extension (subagent) for monitoring MySQL/MariaDB databases
Requires: netxms-dbdrv-mariadb = %{version}-%{release}

%description agent-mariadb
This package extends agent to collect health metrics and statistics from one of more MySQL/MariaDB instances.

%files agent-mariadb
%{_libdir}/netxms/mariadb.nsm
%{_libdir}/netxms/mysql.nsm


### netxms-agent-mongodb
%package agent-mongodb
Summary: Agent extension (subagent) for monitoring MongoDB

%description agent-mongodb
This package extends agent to collect health metrics and statistics from one or more MongoDB instances.

%files agent-mongodb
%{_libdir}/netxms/mongodb.nsm


### netxms-agent-pgsql
%package agent-pgsql
Summary: Agent extension (subagent) for monitoring PostgreSQL databases
Requires: netxms-dbdrv-pgsql = %{version}-%{release}

%description agent-pgsql
This package extends agent to collect health metrics and statistics from one of more PostgreSQL instances.

%files agent-pgsql
%{_libdir}/netxms/pgsql.nsm


### netxms-agent-mqtt
%package agent-mqtt
Summary: Agent extension (subagents) for communicating wiht MQTT brokers

%description agent-mqtt
This package extends agent to enable communications with MQTT brokers.
You can both subscribe to topics and publish.

%files agent-mqtt
%{_libdir}/netxms/mqtt.nsm


### netxms-agent-session
%package agent-session
Summary: NetXMS session agent

%description agent-session
This package provides nxsagent, the NetXMS session agent that runs in a user
desktop session and provides screenshot capture and other user-context features.
Supports both X11 and Wayland (via GNOME Shell D-Bus) sessions.

%files agent-session
%{_bindir}/nxsagent
%config(noreplace) %{_sysconfdir}/xdg/autostart/nxsagent.desktop


### netxms-agent-fbdev
%package agent-fbdev
Summary: Agent extension (subagent) for framebuffer screenshot capture

%description agent-fbdev
This subagent provides screenshot capture from the Linux framebuffer device
(/dev/fb*) for headless systems.

%files agent-fbdev
%{_libdir}/netxms/fbdev.nsm


### netxms-agent-vmgr
%package agent-vmgr
Summary: Agent extension (subagents) for monitoring virtualization platforms

%description agent-vmgr
This subagent use libvirt to communicate with any supported virtualization platform -
KVM, Hypervisor.framework, QEMU, Xen, Virtuozzo, VMWare ESX, LXC, BHyve and more.

%files agent-vmgr
%{_libdir}/netxms/vmgr.nsm


### netxms-client
%package client
Summary: Integration and diagnostics tools for the NetXMSX server.

%description client
This package provides various integration tools (e.g. nxshell).

%files client
%{_bindir}/nxai
%{_bindir}/nxalarm
%{_bindir}/nxevent
%{_bindir}/nxnotify
%{_bindir}/nxpush
%{_bindir}/nxshell


### netxms-server
%package server
Summary: Monitoring server core
Requires(post): systemd
Requires(preun): systemd
Requires(postun): systemd
Requires(post): systemd
%if 0%{?fedora} < 43
Requires: (netxms-dbdrv-pgsql = %{version}-%{release} or netxms-dbdrv-mariadb = %{version}-%{release} or netxms-dbdrv-oracle = %{version}-%{release} or netxms-dbdrv-sqlite3 = %{version}-%{release} or netxms-dbdrv-odbc = %{version}-%{release})
%else
Requires: (netxms-dbdrv-pgsql = %{version}-%{release} or netxms-dbdrv-mariadb = %{version}-%{release} or netxms-dbdrv-sqlite3 = %{version}-%{release} or netxms-dbdrv-odbc = %{version}-%{release})
%endif
Requires: netxms-agent = %{version}-%{release}

%description server
...

%post server
%systemd_post netxms-server.service

# compile MIBs (user uploaded MIBs first so they override bundled modules with the same name)
%{_bindir}/nxmibc -a -z -d %{_sharedstatedir}/netxms/mibs -d %{_datadir}/netxms/mibs -o %{_sharedstatedir}/netxms/netxms.cmib > /dev/null 2>&1 || :

if [ $1 -eq 1 ]; then
   cat <<__END
NetXMS server is installed but currently stopped.

Additional steps required:

1. Edit default configuration file (%{_sysconfdir}/netxmsd.conf)

2. Create database schema:

   nxdbmgr init

3. Start daemon and enable autostart:

   systemctl start netxms-server
   systemctl enable netxms-server
__END
fi

%preun server
%systemd_preun netxms-server.service

%postun server
%systemd_postun netxms-server.service

%files server
%config(noreplace) %{_sysconfdir}/netxmsd.conf

%{_bindir}/netxmsd
%{_bindir}/nxaction
%{_bindir}/nxadm
%{_bindir}/nxap
%{_bindir}/nxbacnet
%{_bindir}/nxbundle
%{_bindir}/nxdbmgr
%{_bindir}/nxdownload
%{_bindir}/nxethernetip
%{_bindir}/nxget
%{_bindir}/nxmibc
%{_bindir}/nxmibdump
%{_bindir}/nxminfo
%{_bindir}/nxscript
%{_bindir}/nxsnmp*
%{_bindir}/nxupload
%{_bindir}/nxwsget
%{_datadir}/netxms/mibs/*.mib
%{_datadir}/netxms/oui/*.csv
%{_datadir}/netxms/prompts/*
%{_datadir}/netxms/radius.dict
%{_datadir}/netxms/skills/*
%{_datadir}/netxms/sql/*.sql
%{_datadir}/netxms/templates/*.xml
%{_datadir}/netxms/templates/*.json
%{_libdir}/libnxcore.so.*
%{_libdir}/libnxdbmgr.so.*
%{_libdir}/libnxsl.so.*
%{_libdir}/libnxsrv.so.*
%{_libdir}/netxms/*.nxm
# % {_libdir}/netxms/ncdrv/mqtt.ncd
%{_libdir}/netxms/ncdrv/anysms.ncd
%{_libdir}/netxms/ncdrv/dbtable.ncd
%{_libdir}/netxms/ncdrv/dummy.ncd
%{_libdir}/netxms/ncdrv/googlechat.ncd
%{_libdir}/netxms/ncdrv/gsm.ncd
%{_libdir}/netxms/ncdrv/kannel.ncd
%{_libdir}/netxms/ncdrv/matrix.ncd
%{_libdir}/netxms/ncdrv/mattermost.ncd
%{_libdir}/netxms/ncdrv/msteams.ncd
%{_libdir}/netxms/ncdrv/mymobile.ncd
%{_libdir}/netxms/ncdrv/nexmo.ncd
%{_libdir}/netxms/ncdrv/nxagent.ncd
%{_libdir}/netxms/ncdrv/portech.ncd
%{_libdir}/netxms/ncdrv/shell.ncd
%{_libdir}/netxms/ncdrv/slack.ncd
%{_libdir}/netxms/ncdrv/smseagle.ncd
%{_libdir}/netxms/ncdrv/smtp.ncd
%{_libdir}/netxms/ncdrv/snmptrap.ncd
%{_libdir}/netxms/ncdrv/telegram.ncd
%{_libdir}/netxms/ncdrv/text2reach.ncd
%{_libdir}/netxms/ncdrv/textfile.ncd
%{_libdir}/netxms/ncdrv/twilio.ncd
%{_libdir}/netxms/ncdrv/webhook.ncd
%{_libdir}/netxms/ncdrv/websms.ncd
%if 0%{?rhel} != 10
%{_libdir}/netxms/ncdrv/xmpp.ncd
%endif
%{_libdir}/netxms/ndd/
%{_libdir}/netxms/pdsdrv/
%{_sharedstatedir}/netxms/
%ghost %{_sharedstatedir}/netxms/netxms.cmib
%{_unitdir}/netxms-server.service


### netxms-dbdrv-sqlite3
%package dbdrv-sqlite3
Summary: Middleware for interfacing with SQLite3 database engine

%description dbdrv-sqlite3
...

%files dbdrv-sqlite3
%{_libdir}/netxms/dbdrv/sqlite.ddr


### netxms-dbdrv-pgsql
%package dbdrv-pgsql
Summary: Middleware for interfacing with PostgreSQL database engine

%description dbdrv-pgsql
...

%files dbdrv-pgsql
%{_libdir}/netxms/dbdrv/pgsql.ddr


## netxms-dbdrv-mariadb
%package dbdrv-mariadb
Summary: ...

%description dbdrv-mariadb
...

%files dbdrv-mariadb
%{_libdir}/netxms/dbdrv/mariadb.ddr


### netxms-dbdrv-odbc
%package dbdrv-odbc
Summary: Middleware for interfacing with any compatible database engine via ODBC

%description dbdrv-odbc
...

%files dbdrv-odbc
%{_libdir}/netxms/dbdrv/odbc.ddr


### netxms-dbdrv-oracle
%if 0%{?fedora} < 43

%package dbdrv-oracle
Summary: Middleware for interfacing with Oracle database engine
Requires: (oracle-instantclient-basic or oracle-instantclient-basiclite or oracle-instantclient19.10-basic or oracle-instantclient19.10-basiclite)

%description dbdrv-oracle
...

%files dbdrv-oracle
%{_libdir}/netxms/dbdrv/oracle.ddr

%endif

### netxms-reporting
%package reporting
Summary: JasperReports-based reporting server integrated into NetXMS
Requires(post): systemd
Requires(preun): systemd
Requires(postun): systemd
Requires(post): systemd
Requires: netxms-java-base = %{version}-%{release}

%description reporting
...

%post reporting
%systemd_post netxms-reporting.service

%preun reporting
%systemd_preun netxms-reporting.service

%postun reporting
%systemd_postun netxms-reporting.service

%files reporting
%{_bindir}/nxreportd
%{_libdir}/netxms/java/activation-*.jar
%{_libdir}/netxms/java/checker-qual-*.jar
%{_libdir}/netxms/java/commons-beanutils-*.jar
%{_libdir}/netxms/java/commons-collections-*.jar
%{_libdir}/netxms/java/commons-daemon-*.jar
%{_libdir}/netxms/java/commons-digester-*.jar
%{_libdir}/netxms/java/commons-logging-*.jar
%{_libdir}/netxms/java/ecj-*.jar
%{_libdir}/netxms/java/error_prone_annotations-*.jar
%{_libdir}/netxms/java/jackson-annotations-*.jar
%{_libdir}/netxms/java/jackson-core-*.jar
%{_libdir}/netxms/java/jackson-databind-*.jar
%{_libdir}/netxms/java/jackson-dataformat-xml-*.jar
%{_libdir}/netxms/java/jasperreports-*.jar
%{_libdir}/netxms/java/jcommon-*.jar
%{_libdir}/netxms/java/jfreechart-*.jar
%{_libdir}/netxms/java/mail-*.jar
%{_libdir}/netxms/java/mariadb-java-client-*.jar
%{_libdir}/netxms/java/mjson-*.jar
%{_libdir}/netxms/java/mssql-jdbc-*.jar
%{_libdir}/netxms/java/mysql-connector-j-*.jar
%{_libdir}/netxms/java/nxreportd-*.jar
%{_libdir}/netxms/java/ojdbc*-*.jar
%{_libdir}/netxms/java/openpdf-*.jar
%{_libdir}/netxms/java/postgresql-*.jar
%{_libdir}/netxms/java/protobuf-java-*.jar
%{_libdir}/netxms/java/stax2-api-*.jar
%{_libdir}/netxms/java/woodstox-core-*.jar
%{_libdir}/netxms/java/xercesImpl-*.jar
%{_libdir}/netxms/java/xml-apis-*.jar
%{_unitdir}/netxms-reporting.service

%changelog
* Wed Dec 23 2026 Alex Kirhenshtein <alk@netxms.org> - 7.1.0-1
  * Device compliance assessment: compliance policies with conditions on firmware version, object attributes, stored device configuration, and NXSL scripts
  * Vulnerable firmware detection using signed vulnerability advisory bundles (new command line tool nxbundle for building bundles)
  * Network device drivers report firmware information
  * DHCP server monitoring (Kea, dnsmasq, and Windows DHCP Server via agent; MikroTik, Cisco IOS, and Dell switches via network device drivers)
  * BACnet support: data collection from BACnet/IP devices directly, through agent proxy, or through gateway node
  * Reworked DCI anomaly detection (statistical engine with baseline for each time slot)
  * Named DCI retention policies
  * Grouping of DCIs by tag, origin, status, template, instance discovery prototype, or related object
  * Aggregation on cluster for DCIs with instance discovery
  * DCI unit "Uptime" renamed to "TimeSpan"
  * Alarm flap detection
  * Event processing policy rules can be moved to another chain
  * Event processing policy rule no longer matches when its filtering script fails
  * Link aggregation membership is read from devices and agents and shown in port and VLAN views
  * Lane number for breakout (split) ports
  * Link layer neighbor list is saved in database, so layer 2 topology is complete right after server restart
  * New "Neighbors" view with raw neighbor records from all topology sources
  * MIB walk uses SNMP GETBULK requests when supported by device
  * Faster reading of switch forwarding database
  * Device configuration backup over NETCONF for devices without driver-specific backup support
  * Added driver for Waystream switches
  * Support for HPE iLO 7 and iLO 8
  * Uploaded MIB files override bundled modules with the same name
  * Saved AI assistant chats
  * New AI assistant tools check-connectivity and get-object-timeline
  * AI assistant can create and update almost all types of dashboard elements
  * MCP endpoint serves protocol revision 2026-07-28 and delivers AI skills via Skills extension
  * Traffic observer: history charts, conversation map, and template for observation points
  * Energy KPI engine for data center facilities
  * Network map layers with visibility set by each user
  * Drop-down list of map objects in network map search bar
  * New dashboard element "scripted status indicator"
  * Agent log file can be viewed or downloaded from management console
  * Many new WebAPI endpoints (object change stream, SNMP walk, network path trace, agent policies, inventory, saved AI chats, and others)
  * Authentication tokens can be restricted to web API scope
  * OpenTelemetry export: resource attributes for location, power domain, cooling zone, and hardware identity; DCI tags as data point attributes
  * FreeBSD, AIX, and Solaris agents provide metrics, lists, tables, and actions previously available only on Linux
  * Zone awareness in Solaris agent
  * Agent actions can be defined as configuration sections with individual execution timeout
  * Web service custom requests return response headers and can bypass agent cache
  * Agent host name and hardware ID can be embedded into server-issued agent certificates
  * Optional check of agent tunnel source address against primary IP address of the node
  * Agent communication is always encrypted (removed Agent.DefaultEncryptionPolicy, RequireEncryption, and node flag "Force encryption")
  * OpenSSL 1.1.1 or newer is required for all components
  * Dropped support of NXCP protocol version 1
  * Values of secret server configuration variables are write-only
  * User database sent to users without right to manage users contains only directory fields
  * Network credentials of a zone can be read only by users with modify access to the zone
  * Download of agent configuration from server is controlled by new server configuration variable Agent.EnableConfigDownload (off for new installations)
  * NXSL file I/O functions require new system access right
  * NXSL method Event.getParameter uses one-based indexes
  * New NXSL function FormatTimeSpan replaces deprecated SecondsToUptime
  * Improved NXSL interpreter performance
  * Faster server startup on PostgreSQL with large number of data collection targets
  * Server configuration variable Server.CommandOutputTimeout renamed to Client.ObjectTools.OutputTimeout
  * Removed object status "Testing"
  * Dropped support of Informix
  * Compiler with C++14 support is required for building from sources
  * Fixed issues:
  *   #628 / NX-422 (Sparkling (flapping) alarms)
  *   #987 / NX-777 (Ability to group DCIs into flat list (or tree structure?))
  *   #2448 / NX-2241 (Display inherited responsible users in object's properties)
  *   #2484 / NX-2277 (Keep and show raw topology data)
  *   #2941 / NX-2738 (Allow user to specify scaling for rack dashboard element)
  *   #3193 (Named DCI retention policies)
  *   #3437 (Driver selection and binding for non-SNMP devices)
  *   #3590 (Per-action execution timeout override)
  *   #3607 (Add fifth coordinate (lane / sub-port) to interface physical location)
  *   #3608 (Cisco Nexus driver misparses breakout (split port) interface names as FEX ports)
  *   #3717 (Scripted status indicator dashboard element with list of items generated by NXSL script)
  *   #3728 (Gate NXSL file I/O functions behind a system access right)
  *   #3749 (Values substituted for $N in exec form commands can break element boundaries)
  *   #3757 (Model link aggregation membership; show LAG members on Ports tab and in interface list)
  *   #3799 (Beacon-based correlation: recovery events after network connectivity restore are not correlated)
  *   #3807 (nxsl: Event.getParameter(index) is zero-based while $N, parameters[] and setParameter() are one-based)
  *   #3835 (KPI engine increment 2: slot catalog, binding resolution, metering profile, proxy declarations and gap map)
  *   #3839 (DHCP server monitoring)
  *   #3842 (Network maps: element layers with visibility toggle)
  *   #3866 (ICMP fallback in interface status poll can ping the wrong host and block node-down detection)
  *   #3870 (Out-of-the-box object tool for viewing agent log)
  *   #3878 (AI subsystem: streamline terminology (assistant/operator/task/worker, tool) and add parallel workers)
  *   #3880 (AI tool get-object-timeline: unified chronological history of an object)
  *   #3882 (AI tool check-connectivity: live DNS/ICMP/TCP reachability test from a node or the server)
  *   #3886 (AI tool flags bitmask: hide AI-internal tools from MCP and send MCP tool annotations)
  *   #3890 (Rework DCI anomaly detection: per-slot robust baselines + CUSUM drift detection replace per-poll isolation forest and LLM-only profile)
  *   #3894 (Stop producing object status TESTING for interfaces)
  *   #3902 (KPI engine increment 3: engine cycle, settlement, daily records, EED-2026 definition set and window derivation)
  *   #3914 (OTLP export: location context resource attributes (facility, room, rack, zone))
  *   #3915 (OTLP export: power chain and cooling zone resource attributes)
  *   #3916 (OTLP export: correct resource identity for sensors, racks and facility objects)
  *   #3917 (OTLP export: configurable service.name policy)
  *   #3918 (OTLP metric export: DCI user and system tags as data point attributes)
  *   #3920 (OTLP event forwarding: share resource attributes with metric export)
  *   #3924 (Routing Table GUI times out on large SNMP tables — GETNEXT performance and cache refresh behaviour)
  *   #3925 (Support SNMP GET-BULK for MIB walking)
  *   #3932 (Rename DCI unit "Uptime" to "TimeSpan" and handle negative values)
  *   #3939 (Do not allow builds without encryption support)
  *   #3940 (Return response headers and allow cache bypass in CMD_WEB_SERVICE_CUSTOM_REQUEST)
  *   #3948 (nxmc: move EPP rules to another chain; paste into empty chain not possible)
  *   #3958 (Server.CommandOutputTimeout: rename to Client.ObjectTools.OutputTimeout, apply to agent and SSH command tools, fix description)
  *   #3960 (Network map: drop-down list of map objects next to search field)
  *   #3966 (Stored descriptions of UseFQDNForNodeNames, ResolveNames, OTLP.LogUnmatchedResources and SYS_IF_DELETED contradict the code)
  *   #3985 (Uploaded MIB cannot override bundled module with the same name)
  *   #4006 (MCP tools/call reports failed tool calls as successful unless the text starts with "Error:")
  *   #4026 (WebSocket poll output keeps blocking on a stalled client while holding the poller lock)
  *   #4039 (Integer configuration variables are stored without validation and parsed leniently)
  *   #4042 (OTLP: instance discovery keys collide for distinct attribute sets, colliding series overwrite a single instance DCI)
  *   #4048 (Generic NETCONF configuration backup fallback for devices without driver-specific backup support)
  *   #4058 (Write-only secrets in server configuration variables)
  *   #4061 (Package deployment creates jobs for unmanaged nodes)
  *   #4062 (NXCP: limit CMD_LOAD_USER_DB, CMD_GET_SELECTED_USERS and user DB update notifications to directory fields for sessions without MANAGE_USERS)
  *   #4067 (Firmware information for network devices: driver interface, normalized versions with per-platform comparison, storage, change event)
  *   #4077 (Discovery conflict for access points with IP address)
  *   #4111 (add additional context commands to mac address search)
  *   #4115 (Link layer neighbor list is lost on server restart; layer 2 topology incomplete until topology poll completes)
  *   #4116 (Device compliance policies: assessment module, condition evaluator, findings, local policies on firmware, object attributes and stored configuration)
  *   #4117 (Vulnerable firmware detection: signed advisory bundles, matching of device firmware against vendor advisories, ingest tool)
  *   #4119 (Wrong VLAN ID in switch forwarding database on devices where FDB ID differs from VLAN ID)
  *   #4121 (FDB reader sends one SNMP request per forwarding database entry)
  *   #4130 (Alarm actions treat subordinate alarms differently in nxmc and WebAPI)
  *   #4137 (nxdbmgr -E check leaves database locked when a fix is required)
  *   #4138 (WideStringFromMBStringSysLocale returns unterminated string when locale conversion fails)
  *   #4139 (QueueBuffer violates the One Definition Rule in GCC LTO builds)
  *   #4141 (Automatic binding cannot re-bind agent with expired certificate while server-initiated tunnel to the node is active)
  *   #4144 (Automatic tunnel binding can select wrong node when several nodes have the same agent ID and hardware ID)
  *   #4145 (Agent self-monitoring templates: auto-apply only essential DCIs)
  *   #4149 (Agent: stored event with record ID 0 is never deleted and is sent again on each synchronization)
  *   #4150 (MCP: deliver skills via Skills extension (SEP-2640), add server instructions, close spec conformance gaps)
  *   #4151 (LLDP: remote port description not read for LLDP-V2-MIB and local port lookup on remote node never matches)
  *   #4152 (Generic UNIX template creates file system DCIs for excluded file system types when FileSystem.Type cannot be read)
  *   #4153 (Server console: filter for "show tunnels")
  *   #4154 (Agent tunnel metadata is read unsynchronized while tunnel setup writes it)
  *   #4155 (SYS_TUNNEL_HOST_DATA_MISMATCH is generated when replaced tunnel has not completed setup)
  *   #4157 (Agent tunnels: optional hostname and hardware ID in server-issued agent certificates, validated on tunnel setup)
  *   #4159 (macOS: tables on object overview page capture scrolling and bounce instead of scrolling the page)
  *   #4160 (Object access snapshot for system user fails with "out of range for type bigint")
  *   #4161 (Package deployment: configurable installation timeout, long-running installers fail on agent session timeout)
  *   #4166 (GPS subagent retries serial port open every 30 ms instead of 30 s)
  *   #4167 (Oracle.TableSpace.UsedPct and FreePct are registered as integer but return two decimals)
  *   #4168 (dbquery: result set leak on empty result when AllowEmptyResultSet is off; DB.QueryStatus is unsigned but returns -1)
  *   #4170 (File.FolderCount returns 1 when the path is a regular file)
  *   #4171 (Agent reloads CRLs every 14.4 seconds: CRLReloadInterval (seconds) is used as milliseconds)
  *   #4172 (Agent rejects a trusted self-signed server certificate when server certificate verification is on)
  *   #4173 (Server listed in both UpgradeServers and ControlServers loses control access)
  *   #4175 (SNMP trap proxy reports its listening port as trap source port, INFORM responses go to the wrong port)
  *   #4177 (nxsnmpget and nxsnmpset use the -w value as milliseconds; nxsnmpwalk ignores -w)
  *   #4178 (nxdbmgr option -x (ignore data migration errors) has no effect)
  *   #4179 (nxethernetip GetTCPIPObject ? decrements the instance number instead of incrementing it)
  *   #4181 (Windows server installer puts webhook.ncd into bin, Webhook notification driver is not loaded)
  *   #4184 (Cluster auto-bind script hint names $cluster, the server sets only $container)
  *   #4185 (Web management client ignores Objects.Maintenance.PredefinedPeriods)
  *   #4186 (Agent metrics and tables with wrong registration metadata (type, description, instance columns))
  *   #4187 (Typos in management client labels and nxwsget help)
  *   #4188 (Server ICMP jitter is calculated against the first sample in the buffer instead of the previous sample)
  *   #4189 (Network service type FTP can be selected but netsvc has no FTP check: service is always Critical)
  *   #4190 (LDAP.SyncInterval is read only at server start but is not marked as requiring restart)
  *   #4191 (Server configuration variables: restart flags, defaults and descriptions that do not agree with the code)
  *   #4192 (SYS_TUNNEL_AGENT_ID_MISMATCH: tunnelAgentId and nodeAgentId parameters are swapped)
  *   #4196 (SYS_SNMP_TRAP_FLOOD_ENDED is generated when trap rate drops before flood was detected)
  *   #4197 (Event storm detector counts non-consecutive seconds above threshold towards EventStorm.Duration)
  *   #4200 (Portech driver logs "Invalid sending mode" when mode is not set)
  *   #4201 (Oxidized module reads custom attribute $oxidized.group but never sets it, so group is never sent)
  *   #4202 (Server crash in business service prototype instance discovery when filter script fails for one instance and passes for a later one)
  *   #4203 (Resolve of a single alarm over NXCP requires Terminate alarms right while bulk resolve and WebAPI require Update alarms)
  *   #4205 (Server console: "show arp" prints FDB error text, "at" cannot accept a cron schedule, help omits several commands)
  *   #4206 (WebAPI login logs "Password missing in login request" when the required license is not installed)
  *   #4208 (NXSL GetSyslogRuleMatchCount does not validate the type of the rule name argument)
  *   #4209 (NXSL SimilarityScore returns NaN for two empty strings)
  *   #4210 (NXCP table tool execution refuses a user with "Configure object tools" who is not in the tool access list, WebAPI and the tool list allow it)
  *   #4211 (NXSL: Interface.peerInterface and AccessPoint.peerInterface dereference a null node in the debug message when trusted object check is enabled)
  *   #4212 (NXSL: Alarm.addComment() does not check the argument count and reads above the stack top when called without arguments)
  *   #4214 (NXSL: applyTemplate(), Template.applyTo() and writeMaintenanceJournal() report success and write a success audit record when the operation failed)
  *   #4215 (String::split() loses the input when the string is shorter than the separator (NXSL "a".split(";;") returns an empty array))
  *   #4216 (NXSL: FILE.writeLine("") does not write the line terminator)
  *   #4217 (NXSL: Array.join() drops separators after leading empty elements and doubles them before nested arrays)
  *   #4218 (NXSL: InetAddress.inRange() excludes an address equal to a range limit when the mask lengths differ)
  *   #4219 (GeoLocation.isValid is true for coordinates out of range)
  *   #4220 (NXSL: DiscoveredNode is* attributes are integers, not booleans; Node.getWebService() reports "not integer" for a non-string argument)
  *   #4221 (EPP: a rule matches when its filtering script fails (runtime error or load failure))
  *   #4222 (Hook::RegisterForConfigurationBackup: runtime error is not reported when the node is already registered)
  *   #4223 (Script runtime errors are not reported for SNMP trap transformation scripts and DCI summary table filters)
  *   #4225 (Dashboard element Object Tools: tool button for a container, subnet or cluster throws ClassCastException)
  *   #4226 (Dashboard table DCI chart elements ignore the configured drill-down object)
  *   #4227 (Node property "Force encryption" (agent) has no effect: the flag is stored but never used)
  *   #4228 (Routing table view: NPE on route without next hop)
  *   #4229 (Line chart: date-only X axis labels for long time ranges)
  *   #4230 (Agent communication always encrypted; Agent.DefaultEncryptionPolicy and RequireEncryption removed)
  *   #4231 (Notification channel driver nxagent leaks an RSA key on every message)
  *   #4232 (Network service objects: status of uncheckable service shown as Critical; console does not handle service types TLS, POP3S, SMTPS)
  *   #4233 (Right-clicking the column opens two overlapping menus, with the front one blocking the back.)
  *   #4235 (KPI engine increment 4: energy attribute ledger, ledger qualification and annual snapshots)
  *   #4236 (AI file management tools: wrong path restriction in skill instructions, read-file requests path expansion, list-files cannot list root folders)
  *   #4237 (devbackup: node shows as registered for configuration backup when its driver has no backup support)
  *   #4238 (Concurrent LDAP synchronizations can disable users that the other one created)
  *   #4239 (LDAP synchronization in progress at shutdown can write to the user database after it is saved and cleaned up)
  *   #4240 (Prometheus remote write receiver has no request size or connection limits)
  *   #4241 (NXSL: a runtime error caught inside function call arguments leaves the argument frame open; after 1024 such errors every call fails with error 39)
  *   #4242 (Agent policy create, update and delete in template are not written to audit log)
  *   #4244 (Template removed with "keep DCIs" is bound again after server restart)
  *   #4246 (nxmc web: graph template from object Graphs menu fails with "Invalid thread access")
  *   #4247 (SSH subagent: SSH.CheckShellChannel does not match prompt that starts with CR (Cisco ASA))
  *   #4248 (SNMP routing table: IPv4 routes from ipCidrRouteTable ignored when inetCidrRouteTable has only IPv6 routes)
  *   #4249 (is dificult to see the chat because of dark letters on top of a dark background)
  *   #4252 (Web UI: Find bar in file viewers does not search)
  *   #4253 (Waystream MS8000 switches not detected as bridges despite working SNMP FDB)
  *   #4254 (Server deadlock between configuration poll, status poll scheduling and container auto-unbind on Windows)
  *   #4257 (nxmc: pinned object tool views fail to restore when a target node was deleted)
  *   #4258 (NObject::getCustomAttribute copies attribute value after releasing lock (use-after-free on concurrent set/delete))
  *   #4259 (Oxidized backup IDs are list indexes that shift when a new version arrives; restore can push a different revision)
  *   #4260 (File viewer: exception when an update ends with ESC)
  *   #4261 (Possible server deadlock between node IP address change and agent reconnect)
  *   #4262 (Object change notifications run under the object properties lock and can read the parent list)
  *   #4263 (Opposite relation lock nesting in object deletion and child traversal can deadlock the server)
  *   #4264 (Custom attribute propagation can deadlock with deletion of a child object)
  *   #4265 (Managing an object can block on its own child list lock during status recalculation)
  *   #4266 (Cluster status poll can overrun resource tracking arrays when cluster resources change during the poll)
  *   #4268 (Agent file monitor sends data again when file grows by more than 64 KB between polls)
  *   #4270 (Server activation waits for Oxidized backup status of every registered node)
  *   #4271 (Web console text viewer counts a line twice after append at line start)
  *   #4272 (Server drops all agent events from a node until restart after it accepted an event ID from an agent with its clock ahead)
  *   #4273 (Package deployment: readable failure reason for wusa error codes)
  *   #4274 (nx-collect-server-diag.cmd: -P does not prompt for the password)
  *   #4275 (Database process templates: service-down thresholds can never activate)
  *   #4277 (Optional check of agent tunnel source address against node primary IP address)
  *   #4279 (Slow server startup on PostgreSQL: 4 table existence queries per data collection target)
  *   #4280 (802.1X events send the interface object ID in the interfaceIndex parameter)
  *   #4283 (NXSL: switch statement leaks values on each case comparison until VM is destroyed)
  *   #4284 (NXSL performance optimization)
  *   #4286 (AI assistant: saved chats (persistent per-user chat history, reopen and continue))
  *   #4288 (Desktop remote control does not pass Shift (types lowercase))
  *   #4289 (Improving FreeBSD agent: fix defects and close functionality gaps with Linux subagent)
  *   #4292 (nxdbmgr truncates descriptions of new configuration variables to 255 characters on database upgrade)
  *   #4293 (Improving AIX agent: fix defects and close functionality gaps with Linux subagent)
  *   #4297 (netxmsd started with -q does not stop on SIGTERM: shutdown hangs at "Waiting for listener threads to stop")
  *   #4302 (Improving AI assistant dashboard editing skill)
  *   #4303 (Switch Solaris builds from Oracle Developer Studio to GCC)
  *   #4308 (Agent leaks a file descriptor for each rejected named pipe connection (UNIX))
  *   #4309 ([7.0.6] odbc.ddr + ODBC Driver 18 (SQL Server) truncates Chinese strings in software_inventory, causing PK violation and blocking Syncer)
  *   #4313 (TimescaleDB storage class migration: spurious tasks on DCI creation, data left in intermediate class, duplicates in idata view)
  *   #4314 (Improving Solaris agent: fix defects and close functionality gaps with Linux subagent)
  *   #4315 (Passive discovery and web API requests are processed before server initialization is completed)
  *   #4316 (Improving HPE iLO support: iLO 7 and iLO 8 detection, precise firmware version)
  *   #4318 (BACnet support)
  *   #4319 (Traffic observer: history charts, conversation map and observation point template)
  *   #4320 (KPI engine increment 5: client, WebAPI and scripting access to KPI data)
  *   #4325 (NXSL: "continue" from "switch" and "return" inside "foreach" can leave data stack in wrong state)
  *   #4327 (Inherited custom attribute is not removed after unlink from parent if it is defined higher in the hierarchy)
  *   #4334 (AI assistant skill for energy KPI measurement setup (find meter DCIs, bind them to KPI slots, metering profile, declarations, proxies, computation))
  *   #4335 (Pushed DCI values can be processed twice after agent reconnect when external subagent also pushes data)

* Tue Dec 01 2026 Alex Kirhenshtein <alk@netxms.org> - 7.0.6-1
  * Multiple security fixes
  * Data export tool can export events for included objects
  * Delta calculation is not applied to computed DCIs
  * Container auto-bind can no longer create loops between power domains, cooling zones or collectors
  * Business services: change of DCI status threshold is applied to DCI checks instead of object checks
  * EPP time filter: fixed day of week check for Sunday
  * ICMP poller treats lost packet reported by proxy as loss instead of 10 second response time
  * Configuration variable NetworkDeviceDrivers.BlackList is read correctly
  * Network map link DCIs and dashboard status indicator work with delegated read access
  * Web console: user input in pop-out windows resets session inactivity timer
  * Redis subagent: connection is reset after connectionTTL expires
  * Fixed bundled object tools export file
  * Fixed possible server crash when client session ends while TCP port forwarding channel is being closed
  * kpidirect module added to Windows build and server installer
  * Fixed issues:
  *   #4023 (Redis subagent connectionTTL is parsed but never used)
  *   #4064 ("Go to Template DCI" silently does nothing when the source object is not found)
  *   #4065 (Bundled object_tools.xml imports Tools::WakeUpNode as `$node..wakeUp()`)
  *   #4068 (Console UI freezes on object selection: effective rights fetched synchronously on UI thread)
  *   #4070 (DCI values on network map links not available to users with delegated (read-only map) access)
  *   #4072 (Console UI blocks at startup downloading object tool icons; with background object sync the main window waits for the full sync)
  *   #4073 (Object context menu leaks tool icon images on every opening)
  *   #4074 (Out-of-bounds read in mobile device SESSIONS console output for Blowfish-128 sessions)
  *   #4079 (Crazy timestamps on some DCIs)
  *   #4080 (Console fails on invalid server-defined date/time format pattern)
  *   #4081 (EPP time filter: Sunday is checked against the "day 31" bit)
  *   #4082 (Interface ifTable suffix is not loaded from the database (inverted check))
  *   #4083 (Changing business service DCI status threshold updates object checks instead of DCI checks)
  *   #4084 (Condition DCI function "Sum" always returns null)
  *   #4085 (WebAPI object tool update clears the "TCP tunnel to remote host" flag)
  *   #4086 (Web service definitions: timeout documented in ms, used as seconds; WebAPI default is 30000 s)
  *   #4089 (Data race on static bind-type array in WriteAuditRecord)
  *   #4090 (Access point downSince is reset when moving between non-up states)
  *   #4092 (ICMP poll via proxy records unreachable target as successful 10 second response)
  *   #4094 (Remote control is offered to users without required rights and fails with I/O error)
  *   #4097 (NullPointerException when saving state of SSH or local command output view of object tool with input fields)
  *   #4099 (Clone of restored object tool output view executes tool without asking for masked input fields)
  *   #4100 (Passwords entered in object tool input fields are written to audit log when tool is executed via WebAPI)
  *   #4101 (Audit record of denied SSH command contains values of input fields, and macros are expanded before access check)
  *   #4102 (Passwords entered in input fields of SSH object tool with output are written to audit log)
  *   #4104 (Object and user deletion leaves rows in object_access_snapshot)
  *   #4106 (Subnet name and synthetic mask flag are not saved after netmask correction)
  *   #4108 (Server crash when client session ends while TCP port forwarding is in use)
  *   #4112 (Log calls with severity and debug level mixed up: MySQL and MongoDB subagent configuration errors are not logged)
  *   #4113 (ISC listener logs socket error with wrong string type when send fails)
  *   #4114 (WebAPI: login with 2FA spends two password grace logins)
  *   #4126 (WebAPI: alarm acknowledge, resolve and terminate answer 204 when the action was refused)
  *   #4127 (WebAPI: alarm comments and events answer 200 with empty list on database failure)
  *   #4129 (Web console: activity in pop-out windows does not reset inactivity timer)
  *   #4132 (Dashboard Status Indicator (object) ignores Delegated read: shows [id] and wrong status)
  *   #4134 (Clearing debug level of tag.ID or tag.* also clears level set on the tag itself)
  *   #4135 (Message dumps and traces of mobile.session, sa, agent.tunnel and comm.* ignore debug level set on tag.ID or tag.*)

* Wed Nov 25 2026 Alex Kirhenshtein <alk@netxms.org> - 7.0.5-1
  * nxdbmgr check: new referential integrity and logical consistency checks; duplicate subnets can be merged; "All" and "Skip" answers apply only to prompts of the same kind; per-object data tables are created outside of check transaction
  * Security fixes: table tools require READ access on target node and disabled table tools are rejected; 2FA trusted device tokens are not honored when trusted devices are disabled; NXSL DeleteObject() and NetObj.delete() require DELETE access; OTLP ingestion requires push data access on matched node; EPP save requests are fully validated; fixed value quoting and access filtering in AI log search tools; SSH key import, update and generation are recorded in audit log
  * CAS (SSO) ticket validation rewritten: timeouts, IPv6, SNI and host name verification; system trust store is used when CAS.TrustedCACert is empty; tickets are no longer logged
  * SSH and NETCONF subagents fall back to password authentication when public key login fails and re-validate cached SSH keys with server every 5 minutes, so key rotation and deletion on server take effect
  * New agent action Agent.ResetLocalDatabase (resets local databases of agent and connected external subagent loaders on restart)
  * External subagent loaders reliably reconnect to master agent after agent restart on UNIX and are restarted only after successful launch of replacement agent instance
  * Agent extensions receive shutdown notification with configurable ShutdownTimeout before SIGTERM and are respawned or reconnected after ping timeout instead of being stopped permanently
  * Log parser with auto encoding detects encoding for each opened file (after rotation, truncation or file name change); byte order mark is skipped; BOM-less UTF-16 is detected
  * Windows agent action System.UninstallProduct removes Windows Installer (MSI) products and reports uninstaller failures
  * Server shutdown no longer waits for completion of SNMP walks (routing table, switch forwarding database, ARP cache)
  * TLS handshake uses single deadline for the whole handshake (server tunnel setup, netsvc TLS checks); corrected TLS handshake error reporting
  * Database: failed commit rolls back native transaction; PostgreSQL driver reports commit of aborted transaction as failure
  * Node name resolution: node is no longer marked as modified on every configuration poll when names are synchronized with DNS; name is validated on every resolution path; nodes in non-default zones are resolved through zone proxy
  * Interfaces deleted because node returned empty interface list generate SYS_IF_DELETED event; manually created interfaces are kept
  * Manually set node location is no longer overwritten by agent GPS position or device driver
  * Event message value formatting no longer applies multipliers to dBm and rpm
  * OTLP: fixed handling of array, key-value list and bytes attribute values, host.ip matching, metric value precision and exact metric name lookup; log record attributes take precedence over resource attributes
  * TimescaleDB on-the-fly aggregation works for wide buckets on PostgreSQL 14 and older
  * nxreportd: fixed deadlock on server reconnect; reports are rendered in background thread pool with size configurable via nxreportd.maxThreads
  * Web console: SSH terminal and VNC sessions no longer close after 30 seconds of inactivity; browsers do not run cached script library from a different build; pop-out windows no longer share display-bound resources with main window; welcome page no longer hangs when changelog host is unreachable
  * Take screenshot action is available for Linux nodes
  * BIND 9 subagent: 64-bit counters, zero counters omitted by BIND are reported as 0
  * Tuxedo subagent: multiple fixes in client, server, queue and service group metrics; fixed possible agent crash in Tuxedo.IsMasterMachine
  * Prometheus subagent: correct handling of non-ASCII label values on non-UTF-8 locales; metric names with colons can be mapped
  * GPS subagent recognizes NMEA sentences from any talker ID (multi-GNSS receivers)
  * Fixed malformed SMS PDUs for long messages and international phone numbers
  * ntopng connector probes capability set instead of using fixed one; empty interface list is treated as successful discovery
  * Chat bots: Telegram sends literal text as written; fixed Mattermost reconnect delay; chat bot cannot be created or renamed over existing notification channel
  * nxlptest: implemented option -i (read records from standard input)
  * Bundled Fortinet MIBs updated to FortiOS 7.4.8 versions
  * Removed debug console command "raise"
  * Fixed issues:
  *   #3698 (nxdbmgr check: creating many per-object data tables in one transaction exhausts PostgreSQL lock table; failure not propagated)
  *   #3949 (Web console SSH terminal and VNC sessions close after 30 seconds of inactivity)
  *   #3950 (SSH and NETCONF subagents treat successful public key probe as completed login)
  *   #3951 (SSH and NETCONF subagents never invalidate cached SSH keys, key rotation on server is ignored)
  *   #3952 (SSH key import, update and generate via NXCP write no audit record on success)
  *   #3953 (Group member update sends wrong user database notifications and leaves clients with wrong membership)
  *   #3954 (nxdbmgr check: "All" answer applies across different prompt kinds within a stage and can delete nodes without asking)
  *   #3955 (Failed database commit can leave native transaction open while libnxdb treats it as closed)
  *   #3959 (Authentication token dialogs: Missing expiration label and clipped "Issue New..." button)
  *   #3962 (Agent extensions: shutdown notification is never delivered, SIGTERM sent without grace period)
  *   #3963 (Agent extensions: ping timeout or shutdown_notice stops the extension for good instead of respawning or reconnecting)
  *   #3964 (AI message panel prints every displayed message to stdout (Jetty log in web console))
  *   #3967 (SyncNamesWithDNS marks the node modified on every configuration poll even if the name is unchanged)
  *   #3968 (Node name resolution applies FQDN truncation and the systemd record filter to the primary-IP lookup only)
  *   #3969 (Node name resolution falls back to the server's own resolver for nodes in non-default zones)
  *   #3970 (Empty interface list deletes all interfaces without SYS_IF_DELETED, alarms stay open)
  *   #3971 (Event message value formatting applies multipliers to dBm and rpm)
  *   #3972 (OTLP: array attribute values become empty strings, default host.ip matching rule never matches compliant senders)
  *   #3973 (OTLP: exact metric name lookup matches instance discovery prototypes, no instances are created)
  *   #3974 (HFCL bridge: domain-wide wireless station list parses the device list instead of the client list)
  *   #3977 (Property dialog scroller not resized when a page shows or hides a section)
  *   #3981 (TCP port forwarder: cancelled proxy setup posts its error into a later session)
  *   #3986 (chat bots: bot named like an existing notification channel gets no channel, and rename renames the standalone one)
  *   #3987 (chat bots: Telegram applies ParseMode to literal chat bot text)
  *   #3988 (chat bots: Mattermost reconnect delay grows to 320 s, past MAX_RECONNECT_DELAY)
  *   #3990 (Web console can run a cached nxmc-library.js from a previous build after an upgrade)
  *   #3995 (nxreportd: permanent deadlock in CommunicationManager when netxmsd reconnects while receiver is busy)
  *   #3996 (ntopng connector reports a fixed capability set: host alias sync shown as available with a read-only token)
  *   #3997 (ntopng: empty interface list treated as failed discovery, removal policy never runs)
  *   #4001 (BIND 9 subagent registers counters as 32-bit unsigned)
  *   #4002 (BIND 9 subagent: port 65535 rejected, wrong ConfigTime description and error message)
  *   #4003 (BIND 9 metrics for counters that are still zero return "not supported")
  *   #4005 (GPS subagent ignores GN (multi-GNSS) NMEA sentences)
  *   #4007 (nxcsum crashes when the file argument is missing)
  *   #4008 (nxlptest match message has four format placeholders but three arguments)
  *   #4009 (nxlptest -i (read standard input) is accepted but does nothing)
  *   #4010 (OpenAPI describes take-screenshot 403 as missing read access)
  *   #4011 (Prometheus subagent filters and mappings mishandle non-ASCII label values on non-UTF-8 locales)
  *   #4013 (Prometheus subagent: colon in mapped metric names, empty filter argument, logger underflow, SampleCount description)
  *   #4014 (SMS PDU mode builds malformed PDUs for long messages and international numbers)
  *   #4015 (Tuxedo.Client.Machine and EnduroX.Client.Machine return the client name)
  *   #4016 (Tuxedo.IsMasterMachine can crash the agent when the machine list is not loaded)
  *   #4017 (Tuxedo QueryLocalData bit 8 (service groups) has no effect)
  *   #4018 (Tuxedo.Server.ProcessedRequests and ProcessedWorkloads do not return totals)
  *   #4019 (Five Tuxedo.ServiceGroup metrics always return "not supported" in the Tuxedo build)
  *   #4020 (Tuxedo subagent: queue count types, instance lookup errors, ACTIVE state and host name matching)
  *   #4022 (Remove debug console command "raise")
  *   #4024 (Agent GPS position overwrites a node location set to Manual)
  *   #4025 (Take screenshot is offered only for Windows nodes although Linux session agents support it)
  *   #4027 (Westerstrand driver location stops updating after #4024 because it reports GL_MANUAL)
  *   #4031 (Web pop-out windows share the main display's ObjectIcons images)
  *   #4033 (MapDataSource last-value requests put table column/instance in the wrong fields)
  *   #4034 (Timestamp::fromTime overflows on extreme client-supplied times)
  *   #4035 (TSDB on-the-fly aggregation may fail for buckets wider than INT32_MAX ms)
  *   #4036 (Table tool execution does not check access rights on the target node)
  *   #4037 (EPP save request validation and upload state handling)
  *   #4038 (EPP rule records are not matched to the save request that started the upload)
  *   #4040 (2FA trusted device tokens are honored when trusted devices are disabled)
  *   #4041 (SSO ticket handling: ticket logged, not wiped, inserted into CAS request unchecked)
  *   #4043 (OTLP: log record attributes are discarded when a resource attribute has the same key)
  *   #4044 (Agent list object tool: regex capture offsets buffer sized by column count, not capture count)
  *   #4045 (Agent.LocalDatabase.Status never reports 2 (schema upgrade failure))
  *   #4046 (Log parser with auto encoding keeps the encoding detected from the first file)
  *   #4047 (NXCP execTableTool runs disabled table tools)
  *   #4049 (TLS handshake retries restart the full timeout on every partial read/write (server tunnel setup, netsvc TLS checks))
  *   #4050 (netsvc: TLS certificate check leaks socket when StartTLS negotiation fails)
  *   #4051 (Agent restarts external subagent loaders before restart helper launch succeeds)
  *   #4052 (Windows agent: System.UninstallProduct does not remove MSI products and reports success)
  *   #4054 (Server shutdown waits for SNMP snapshot walks to finish, so slow routers push `systemctl stop` into SIGKILL)
  *   #4055 (nxmc web UI: welcome page hangs on blank page when changelog host is unreachable)
  *   #4056 (External subagent loader stays disconnected from master agent after agent restart on UNIX)

* Wed Nov 18 2026 Alex Kirhenshtein <alk@netxms.org> - 7.0.4-1
  * Server UDP receivers (syslog, SNMP trap receiver, built-in SNMP agent) bind every address from ListenAddress list instead of falling back to loopback
  * SNMPv3: agents that silently drop requests outside of time window are no longer left unreachable after server restart or device reboot
  * Fixed loss of SNMP responses larger than 2048 bytes on UDP transport
  * Fixed certificate login validation
  * NXCP security fixes: validation of encrypted and compressed message sizes
  * DCI data export includes inventory of metric owners (objects.csv with object class, hardware type, vendor, model, SNMP object ID, etc.)
  * make install removes obsolete network device drivers left over from older releases
  * Fixed false OSPF neighbor change detection
  * Fixed issues:
  *   #3889 (netxmsd 7.0.2 SIGSEGV in NXSL method dispatch from script DCI shortly after startup)
  *   #3921 (Scheduled maintenance exit is ignored for containers, children stay in maintenance)
  *   #3923 (UltraVNC screen blanking in Remote Control)
  *   #3926 (EPP rule editor: "Perform AI-based incident analysis" option on Incident page does not follow "Create incident" state)
  *   #3927 (TimescaleDB aggregation backfill fails on valid String DCI values: installed numeric filter contains unescaped dot)
  *   #3933 (Server crash: unbounded recursion in Component::buildTree on malformed ENTITY-MIB data)
  *   #3938 (SNMPv3 agents that silently drop out-of-time-window requests stay unreachable after server restart or device reboot)
  *   #3943 (Certificate login validation fixes)
  *   #3944 (Server: SNMP trap, syslog and SNMP agent listeners ignore ListenAddress list, bind to loopback)
  *   #3945 (nxmc floor plan editor: cancelled Add element keeps the element; object switch drops unsaved edits)

* Wed Nov 11 2026 Alex Kirhenshtein <alk@netxms.org> - 7.0.3-1
  * New server configuration variable Agent.TLS.ReverseTunnels (disabled/allowed/preferred) for controlling use of TLS tunels to agents
  * Modbus: unit ID from DCI metric and from Modbus sensor is honored; DCIs on sensors are collected with sensor's unit ID
  * File transfer over encrypted connection is aborted on encryption or send failure instead of being reported as successful with missing data
  * New agent and server configuration parameter CurlSSLBackend
  * libcurl uses Windows certificate store when no CA bundle is configured
  * Docker connector no longer disables TLS verification on Windows
  * New AI assistant tool get-node-health (one-call OS health snapshot of a node with pre-evaluated findings)
  * AI security fixes
  * DCI data export includes delta method, transformation flag, time zone and SHA-256 digests
  * Network map link color calculation script can access link via global variable $link
  * FDB entries with status other(1) (e.g. MAC addresses authorized by port security or 802.1X) are no longer discarded
  * JUNIPER driver recognizes CLI prompt on devices without configured host name
  * SYS_NODE_UNREACHABLE events caused by agent tunnel being down are correlated to SYS_NETWORK_CONN_LOST
  * Hardware inventory: storage device and network adapter index changes no longer cause spurious component added/removed events
  * Windows: mysql.ddr is treated as alias for mariadb.ddr (MySQL driver removed from Windows build)
  * Agent web service requests: fixed bearer authentication; improved workarounds for memory leaks in old libcurl versions
  * Added Chinese (Simplified) translation of management console
  * Fixed issues:
  *   #3868 (Hardware inventory: storage device index changes cause spurious component added/removed events)
  *   #3869 (Bundled libcurl on Windows has no trusted CA roots, https verification fails with curl error 60)
  *   #3871 (Docker connector disables TLS verification on Windows and depends on OpenSSL-only curl callback)
  *   #3872 (Empty user variable values cannot be stored on Oracle (ORA-01400 on user_profiles.var_value))
  *   #3873 (Decommission with "Clear IP addresses" leaves interfaces in zone address index: former IP "already in use" until server restart when zoning is enabled)
  *   #3874 (Windows server installer: upgrade from <7.0 with `DBDriver = mysql.ddr` leaves server unable to start)
  *   #3875 (Create public SSH key from private automatically)
  *   #3876 (SSH terminal via agent proxy disconnects after login (libssh 0.11+))
  *   #3877 (Modbus data collection ignores unit ID from DCI metric and from Modbus sensors)
  *   #3879 (Web console: inactivity timeout never fires while node Overview is open)
  *   #3881 (HPE Comware FDB entries with status other(1) are discarded — configurable acceptance policy requested)
  *   #3883 (AI tool get-node-health: one-call OS health snapshot of a node with pre-evaluated findings)
  *   #3885 (MinGW subagent build: embedded resource (parser XML) is not rebuilt when the embedded file changes)
  *   #3892 (MCP endpoint must work standalone without AI provider: core tools, NXSL ai_tool scripts and disabled-items list are skipped when InitAIAssistant() bails out on missing provider)
  *   #3893 (Device driver data is not reset when node's network device driver changes)
  *   #3895 (Data export download fails in web console)
  *   #3897 (aifileops log_tail/log_grep only see the first 10000 lines of a file)
  *   #3898 (AI log/incident search tools: no row limit on Oracle, negative limit accepted, hard-coded LIMIT breaks MSSQL/Oracle/DB2)
  *   #3899 (execute-agent-tool discards agent error details and returns only numeric error code)
  *   #3900 (Add server configuration variable Agent.TLS.ReverseTunnels (disabled/allowed/preferred) to control server-initiated (reverse) agent TLS tunnels globally)
  *   #3901 (Node::connectToAgent() establishes reverse TLS tunnel while reusing alive legacy NXCP connection, leaving tunnel unused)
  *   #3903 (Allow map link color scripts to distinguish parallel links)
  *   #3904 (JUNIPER driver: CLI prompt without host name not recognized, {master:0} line left in configuration read via interactive SSH)
  *   #3905 (File transfer over encrypted connection reported success with missing data)
  *   #3906 (AI operator owner can be set to any user, allowing privilege escalation via MANAGE_AI_OPERATORS)
  *   #3907 (Race condition in server object index reader/writer handshake)
  *   #3908 (NetXMS 7.0.2: recurring agent tunnel timeouts, proxy polling failures and unexpected agent process termination)

* Tue Nov 03 2026 Alex Kirhenshtein <alk@netxms.org> - 7.0.2-1
  * Built-in SNMP agent supports SNMPv3 (USM, authNoPriv and authPriv) and honors SNMP.Agent.AllowedVersions; community, allowed versions and SNMPv3 user are reloaded on configuration change
  * SNMP: FLOAT, DOUBLE, INTEGER64 and UINTEGER64 values are encoded as Opaque-wrapped varbinds and accepted by nxsnmpset and NXSL SNMPSet(); fixed decoding of Opaque-wrapped DOUBLE values
  * Agent tunnels with externally provisioned certificates can be bound from tunnel manager, management console, NXSL and WebAPI
  * Agent ListenAddress accepts comma-separated list of addresses
  * Automatic network map layouts fit map size or visible area and use deterministic Spring, Radial and tree layouts; Grid layout removed; management console no longer hangs on network maps with many objects
  * Chart data sources can be toggled on and off by clicking legend entries or via "Data sources" submenu
  * Agent file manager: path bar to open folder by typed path, optionally as tree root
  * User groups: "close other sessions after login" option
  * AI assistant: context window usage indicator in chats with auto-detection of model context size; new "object-management" skill for setting interface expected state and object management status
  * Configuration export reports agent policy files that cannot be exported; file delivery policy files are restored on configuration import and validated before being written
  * WebAPI: bulk DCI current values endpoint, endpoints for radio interfaces and wireless stations; DCI origin, data type, status and threshold severity are reported by symbolic names ("sourceType" replaced by "origin"); login and status responses include user details
  * Device configuration backup module (devbackup) moved to open source core
  * Fixed memory leaks in management console table and tree viewers and dashboards; fixed UI deadlock in alarm list when blinking of outstanding alarms is enabled
  * Agent tunnel sessions from servers not listed in server access lists get minimal access
  * MS SQL and ODBC drivers: re-executing prepared SELECT no longer fails with "Invalid cursor state"
  * Hardware inventory: storage device serial numbers are reported; fixed possible agent crash in Hardware.StorageDevices on Linux
  * Windows Store package inventory no longer changes USER/NAME between polls
  * Solaris: Process.PrivateRSS and Process.PrivateMemoryUsage no longer count shared anonymous memory
  * Weather subagent updates current values between forecast downloads; MQTT subagent decodes obfuscated broker passwords
  * Multiple NXSL fixes (range(), compound assignment operators, mapList(), Interface utilization attributes and others)
  * Workarounds for memory leaks in libcurl before 8.5 and OpenSSL before 3.0
  * Fixed issues:
  *   #1775 (File Manager: Ability to type path to open)
  *   #2751 (Display errors if they occur during configuration export)
  *   #3621 (Store package USER/NAME changes between polls while software inventory snapshot is reported complete)
  *   #3671 (Bind of tunnel with externally provisioned certificate fails with RCC 5, no way to set mapping from tunnel manager)
  *   #3793 (Object query: hidden/order columns resolved from first result row only)
  *   #3800 (NXSL: Circuit.interfaces iterates the child list with the parent list size as bound)
  *   #3801 (NXSL: WirelessStation class inherits NetObj methods that cast its data to shared_ptr<NetObj>)
  *   #3802 (NXSL: mapList() returns the table name instead of the list when the mapping table does not exist)
  *   #3803 (Server: DetectAnomalies() dereferences a null DCI for an invalid or deleted DCI ID)
  *   #3804 (NXSL: Net::ResolveHostname() registered with one argument, address family option unreachable)
  *   #3805 (NXSL: `\=` and `%=` missing for array elements, `\=` missing for storage items)
  *   #3806 (NXSL: Interface.inboundUtilization/outboundUtilization return "429496729.5" instead of null when unknown)
  *   #3808 (NXSL: FILE.eof calls feof() on a closed FILE*)
  *   #3809 (nxnotify: three positional arguments accepted, message read past argv)
  *   #3810 (NXSL: range() always yields start and uses the sign of end instead of step direction)
  *   #3811 (NXSL: NetworkMap.backgroundLongitude returns the background latitude)
  *   #3812 (Server: beacon poller reads legacy IcmpPingSize variable, ICMP.PingSize ignored)
  *   #3813 (Server: sql/setup.in out of sync with upgrade procedures (Jira.VerifyPeer, Client.TileServerURL, XMPP.Port))
  *   #3814 (NXSL: NetworkMapLink.updateDataSource() never changes the format of an existing data source)
  *   #3818 (Web UI: SSH terminal and VNC viewer build the WebSocket URL from the servlet context path)
  *   #3819 (Installer: Windows WebUI readme.txt describes Jetty 10 and wrong file names)
  *   #3820 (Agent: wrong data types in metric registration for PhysicalDisk.SmartStatus and Agent.ThreadPool.LoadAverage*)
  *   #3821 (Agent: Net.Wireguard.Interfaces/Peers declare instance column INDEX that does not exist)
  *   #3822 (Agent: File.LineCount returns 1 for an empty file)
  *   #3823 (Log parser: capture group slots left uninitialized for non-participating groups)
  *   #3824 (Server: AIOperator.Instructions.MaxSize described as characters but enforced in bytes)
  *   #3825 (nxsnmpset accepts type names that cannot be converted from string, sends NULL)
  *   #3826 (Built-in SNMP agent ignores SNMP.Agent.AllowedVersions and SNMP.Agent.V3.*)
  *   #3827 (Agent: MQTT subagent does not decode nxencpasswd-obfuscated broker passwords)
  *   #3830 (Cron % step in seconds field matches when time is not divisible by step)
  *   #3831 (Server: configuration variables read at runtime but not registered in setup.in)
  *   #3834 (SNMP: Opaque-wrapped DOUBLE value decoded without byte swap)
  *   #3837 (SNMP: implement SNMPv3 and SNMP.Agent.AllowedVersions in built-in SNMP agent)
  *   #3841 (SNMP: encode FLOAT/DOUBLE/INTEGER64/UINTEGER64 varbinds as Opaque-wrapped values and accept them in setValueFromString())
  *   #3843 (User support notification housekeeping deletes recent notifications and keeps old ones)
  *   #3844 (Solaris: Process.PrivateRSS counts shared anonymous memory)
  *   #3845 (Weather subagent: current values not updated between forecast downloads)
  *   #3846 (Web UI: Embedded Dashboard rotation leaks AlarmList / dashboard elements, heap exhausted after ~2 hours)
  *   #3847 (Dashboard is not rendered at all if one element fails to create)
  *   #3848 (MSSQL/ODBC drivers: re-executing a prepared SELECT fails with "Invalid cursor state")
  *   #3849 (Syslog: resolver cache is keyed by hostname only and ignores zone; expired entries are only evicted on re-lookup)
  *   #3850 (File delivery policy files are not restored on configuration import, and import does not validate file data)
  *   #3851 (AI assistant: context window usage indicator in chats and auto-detection of model context size)
  *   #3852 (AI tools: get-metrics returns DCI origin as numeric code only)
  *   #3853 (Ability to disable / enable chart data sources directly on the chart)
  *   #3855 (Agent connection stays busy after agent rejects file download request)
  *   #3857 (Management console hangs on network maps with many objects)
  *   #3858 (Automatic network map layouts: Radial stacks root nodes, Spring is random and crosses links)
  *   #3859 (User agent 7.0.x fails to start on Windows: "NetXMS User Agent initialization failed")
  *   #3860 (Agent routing table parser stores metric into route type and ignores protocol)
  *   #3861 (Enforce "close other sessions after login" through groups)
  *   #3862 (Agent: support listening on multiple specific addresses)
  *   #3863 (Management console: permanent UI hang (deadlock) in AlarmList with "Blinking outstanding alarms" enabled)
  *   #3864 (Hardware inventory: storage device serial number is always empty)
  *   #3865 (nxdbmgr init and upgrade fail on Oracle before 12.2: index name too long)
  *   #3867 (Linux agent: possible crash and garbage bus type in Hardware.StorageDevices)

* Fri Oct 23 2026 Alex Kirhenshtein <alk@netxms.org> - 7.0.1-1
  * Export of tagged DCI history for external analysis: CSV files in ZIP archive, optional anonymization of object identifiers
  * Beacon-based correlation covers SYS_NODE_UNREACHABLE for nodes reachable only through agent tunnel and works in hot standby mode
  * Web service requests: unfollowed HTTP 3xx responses are reported with redirect URL instead of malformed response; NXSL WebService class exposes redirect URL
  * SSH terminal: concurrent sessions through the same proxy agent are isolated; fixed crashes on session teardown and agent-side channel proxy leak; direct mode works in web console; terminal resize no longer blocks UI
  * Agent on Windows: external subagents and user agents are started in console session when Terminal Services is unavailable
  * Deleting user or group removes all references in access lists, responsible users, trusted devices and saved AI prompts
  * NXSL: fixed argument count and type checks in several functions and methods; NetObj::bind and bindTo return boolean result; Resource.state returns resource state; DCI value retrieval works on TimescaleDB with single-table raw data
  * Windows client installer and nxmc launcher fixes; web UI shows English strings when English is selected on JVM with non-English default locale
  * nxdbmgr returns non-zero exit code on failed upgrade
  * Bundled pugixml updated to version 1.16
  * Fixed issues:
  *   #3693 (User/group deletion leaves rows in responsible_users, graph_acl, object_tools_acl, alarm_category_acl, dci_summary_table_acl, policy_chain_acl, trusted_devices, ai_saved_prompts)
  *   #3729 (Agent: external subagents and user agents are not started on Windows when Terminal Services service is stopped)
  *   #3753 (Beacon-based correlation does not cover SYS_NODE_UNREACHABLE (tunnel-only nodes) or recovery events)
  *   #3754 (HA: beacon correlation never engages because SYS_NETWORK_CONN_LOST is posted on the cluster object)
  *   #3766 (SSH terminal: concurrent sessions through the same proxy agent share a channel ID, keystrokes reach another user's shell)
  *   #3767 (SSH terminal: use-after-free in ClientSession teardown and early channel close, agent channel proxy leaked on shell exit)
  *   #3768 (SSH terminal (web): direct mode fails on Registry.getStateDir(), private key path resolved on web server host)
  *   #3769 (SSH terminal (console): resize blocks SWT UI thread, disconnect during setup is ignored)
  *   #3771 (Export of tagged DCI history for external analysis (CSV in ZIP, optional anonymization))
  *   #3772 (Server cannot read ARP cache from Cisco Firepower devices)
  *   #3773 (Unfollowed HTTP 3xx response reported as malformed response by agent web service request; NXSL WebService.get() cannot distinguish redirect from connection failure)
  *   #3774 (Object access report (HBTF variant): unreadable Groups sheet, missing null checks)
  *   #3776 (Agent: session token fallback can pick non-desktop INTERACTIVE token (follow-up to #3729))
  *   #3777 (Web UI: English selection shows JVM default locale translation (no English bundle, ResourceBundle falls back to Locale.getDefault))
  *   #3778 (Windows client 7.0.0: nxmc.exe fails on startup with "Java application class not found")
  *   #3779 (NXSL: Resource.state returns NetObj state instead of resource state)
  *   #3780 (NXSL: DataCollectionTarget.deleteDCI() reads argv[0] without argc check)
  *   #3781 (NXSL: Alarm.addComment() rejects boolean syncWithHelpdesk argument)
  *   #3782 (NXSL: getValues*/GetDCIValues* broken on TimescaleDB single-table raw data)
  *   #3783 (NXSL: Table.findRowIndexByInstance() registered with fixed argc 1, rejects composite instance)
  *   #3784 (NXSL: Net::ResolveAddress() reads argv[0] without argc check)
  *   #3785 (NXSL: NetObj.createUserAgentNotification() skips UA notification access check)
  *   #3786 (NXSL: HttpRequest/HttpSession attributes missing from class attribute list)
  *   #3787 (NXSL: assert(expression, message) fails with "not a string" for non-string expression)
  *   #3788 (NXSL: GetServerNode() access-denied debug message reads argv[1])
  *   #3789 (Config variables read by server but not registered: ThreadPool.MobileDevices.*, DeviceConfigBackup.*)
  *   #3791 (NXSL: NetObj::bind()/bindTo() ignore linkObjects() result and return null on success)
  *   #3792 (WebAPI: Grafana summary table and object query lists require manage rights)
  *   #3794 (nxdbmgr: upgrade exits 0 on failure)
  *   #3795 (Scripted gauge dashboard element loses its script on XML import (createFromXML has no SCRIPTED_GAUGE case))
  *   #3796 (NXSL ToolBox::SNMPGetOrWalk() fails with "Unknown object's attribute")
  *   #3798 (Server deadlock between LDAP group sync, client notifications and new client sessions (user DB lock vs session list lock))

* Thu Oct 15 2026 Alex Kirhenshtein <alk@netxms.org> - 7.0.0-1
  * Hot standby mode for netxmsd: two server instances share one database, standby takes over automatically when active server fails; split-brain is prevented by database lease, no external cluster manager required
  * Event processing policy rule chains: rules can be grouped into named chains invoked from other rules, with per-chain access control; rules referencing deleted objects are marked in the editor; source object selector shows only event source objects
  * Syslog over TLS (RFC 5425) listener
  * Multiple SNMP agents on one node: additional SNMP agents with their own port and credentials can be configured per node and selected in DCIs and MIB explorer
  * NETCONF support: new libnxnetconf library, NETCONF-based telemetry data collection and configuration backup; network device driver API uses multi-protocol device context; new driver for Cisco Catalyst 9800 wireless controllers
  * Device configuration restore: stored configuration backup can be pushed back to a device; separate access rights for reading and managing device configuration backups
  * Server-initiated agent tunnel over TLS (reverse tunnel) as alternative to proprietary NXCP encryption for direct server to agent connections
  * Embedded SSH terminal in management console, connecting through agent SSH channel relay or directly over TCP proxy
  * Traffic observer framework for integration with external traffic analysis systems; ntopng is the first connector
  * AI: AI Operators (perpetual adaptive monitoring loops with standing checks and instructions), unified AI memory store with environment, per-user and per-object memories, interactive chat bots over Telegram, Mattermost and XMPP, and new nxshell tool combining debug console, AI assistant, NXSL execution and object navigation
  * Data center infrastructure model: new object classes Facility, PowerDomain, CoolingZone and Room with floor plan view; racks are data collection targets; per-sample quality attributes for DCI history and computed data origin for engine-owned DCIs
  * Asset management: node components (stack members, transceivers, disks) can be represented as separate assets; "Create asset" action creates and links asset from object
  * Access control: separate object access rights for reading data collection configuration and for ad-hoc script execution; access control lists for DCI summary tables; per-object ACL check on mobile device binding; effective rights calculation scales to thousands of nested groups
  * Per-user regional settings and UI preferences (language, time zone, date/time formats) stored on server and shared between desktop and web clients
  * Data collection: per-DCI "override template settings" flag protects local changes from template updates; last values show actual data collection error reason; {instance} macros are expanded in DCI tags; traffic monitoring template can be applied only to marked interfaces
  * Time zone property on all objects with inheritance from parent containers; structured (JSON) values in custom attributes
  * Recurring maintenance can be scheduled from object context menu and properties
  * Network maps: link aggregation members are drawn as single link; link traffic can be shown as one centered label with direction indicators; web UI map labels match desktop client size and font
  * Incidents view: server-side filtering and three-way state selector
  * Alarm browser: option to show severity and state as icons only; context aware command palette; object sync runs in background instead of modal dialog; fuzzy token search in data collection filter; human-readable time inputs; object context menu fits on small screens
  * Traditional Chinese (zh_TW) translation; hundreds of UI strings that bypassed translation are now translatable
  * NXSL: all integer calculations are performed as signed 64-bit; HTTP client class; hash map initialization with { }; DCI class gets instanceValue attribute and method to set status; alarm category methods; alarm methods return boolean instead of internal result codes; changes made from scripts are written to audit log
  * Audit log records for object modifications name the changed property
  * Notifications: Markdown support in notification channels; Telegram channel can send geolocation and formats 2FA codes as monospace; notification channel drivers and helpdesk link plugins are now server modules
  * Agent: events are acknowledged by server and redelivered after connection interruption; Python subagent support removed; external subagent loader exits when started under excluded user
  * Windows server installer no longer bundles end-of-life OpenSSL 1.1.1 with libpq
  * Fixed issues:
  *   #1385 / NX-1175 (Feature for changing the used port in MIB-Explorer)
  *   #1830 / NX-1620 (Syslog over TLS)
  *   #1866 / NX-1656 ("Edit agent configuration" should show R/O cached version of the config if node is not connected)
  *   #1931 / NX-1721 (Always perform calculations in NXSL as signed 64bit numbers)
  *   #2148 / NX-1939 (Introduce access control for summary tables)
  *   #2232 / NX-2023 (Display actual data collection error reason in last values)
  *   #2269 / NX-2060 (Support for multiple SNMP agents on one node)
  *   #2313 / NX-2105 (Use human readable values when time input is required (e.g. action execution delay))
  *   #2350 / NX-2142 (Context aware "Command Palette")
  *   #2467 / NX-2260 (Option to set recurring maintenance for object from context menu or properties)
  *   #2478 / NX-2271 (Format 2FA code as monospace when sending via telegram notification channel)
  *   #2486 (Telegram: support sending geolocation messages)
  *   #2540 / NX-2334 (Rule chains in EPP)
  *   #2923 / NX-2720 (add method to set dci status)
  *   #3031 / NX-2829 (Show only appropriate object in EPP rule's source object selector)
  *   #3150 (Idea: run object sync in separate thread, and instead of modal dialog show "Loading" in object browser)
  *   #3187 (Add instanceValue attribute to DCI class)
  *   #3188 (Events from agent to server get lost if network connection is interrupted)
  *   #3244 (AI Operator: perpetual adaptive monitoring loops)
  *   #3269 (Add fuzzy search to filter in "Data Collection" view)
  *   #3315 (NXSL HTTP client class)
  *   #3363 (Object "Create asset"  in addition to "Link to asset")
  *   #3364 (Hot standby mode for netxmsd (active/standby HA))
  *   #3369 (Remove Python subagent support)
  *   #3373 (Mobile device session: missing per-object ACL on device binding allows forged data)
  *   #3377 (Transform helpdesk link plugins into server modules)
  *   #3382 (Notification channel drivers: move into server subtree and provide event context in driver API (v5))
  *   #3383 (Interactive chat bots: bidirectional AI assistant access over messaging platforms (Telegram, Mattermost, XMPP))
  *   #3384 (Changes made from NXSL scripts are not written to audit log)
  *   #3385 (Object-modify audit records name only the object, not the changed property)
  *   #3387 (Separate object level access right for ad-hoc script execution)
  *   #3391 (Hide labels for severity and state in alarm browser, they are take quite a lot of space)
  *   #3409 (Separate access rights for network device backups)
  *   #3425 (Device configuration restore (push config to device))
  *   #3429 (Traffic observer framework: integration with external traffic analysis systems (ntopng as first connector))
  *   #3435 (NETCONF support)
  *   #3447 (UB sweep following #3445: uninitialized reads, unaligned access, endianness, dead override)
  *   #3464 (Decide which additional IPv6 address ranges should be excluded from automatic subnet creation)
  *   #3480 (Per-user regional settings and UI preferences (design discussion))
  *   #3481 (Markdown support in notification channels)
  *   #3487 (Add marker on EPP rule if there are some errors)
  *   #3488 (Server-initiated agent tunnel over TLS (reverse tunnel))
  *   #3522 (Server-side incident filtering and three-way state selector in Incidents view)
  *   #3530 (alarm categories - add\modify alarm categories using nxsl)
  *   #3534 (Traffic values on map links overlap interface name labels)
  *   #3537 (Update traffic monitoring template to have option to apply only on marked interfaces.)
  *   #3541 (Separate access right for reading data collection configuration)
  *   #3547 (Real-time line chart ignores DCI configuration (delta calculation, transformation script, units))
  *   #3552 (Link aggregation members drawn as separate links on topology maps since 5.0)
  *   #3562 (Network map: option to show link traffic as one centered label with direction indicators)
  *   #3582 (Duplicate scalar config key across merged agent config sources resolves by unsorted directory order)
  *   #3583 (Add Traditional Chinese (zh_TW) translation)
  *   #3586 (Metadata key SingeTablePerfData is misspelled)
  *   #3588 (Agent action killed by ExternalCommandTimeout reports success with truncated output)
  *   #3592 (UI strings bypass i18n.tr() and cannot be translated; catalogs are 534 msgids behind the code)
  *   #3594 (Representation of node components in asset management)
  *   #3602 (Support structured (JSON) values in custom attributes)
  *   #3625 (Convert Rack to a data collection target)
  *   #3626 (POSIX timezone rule evaluation in libnetxms (TimeZoneRule))
  *   #3627 (Per-sample attributes (quality, bounds, completeness, method) side table for DCI history)
  *   #3628 (New object classes Facility, PowerDomain, CoolingZone)
  *   #3629 (Data origin DS_COMPUTED for engine-owned DCIs)
  *   #3644 (Server installer bundles EOL OpenSSL 1.1.1 via libpq 10)
  *   #3645 (Allow hash map initialization in NXSL using { } instead of %{ })
  *   #3646 (Per-DCI override flag: protect local changes on a template-derived DCI from being overwritten by the template)
  *   #3648 (Add time zone property to all objects)
  *   #3658 (NXSL: Alarm methods should not expose raw RCC codes as return values)
  *   #3661 (Web UI: network map labels are much smaller than in desktop client and use serif font)
  *   #3667 (Room object class and data center floor plan)
  *   #3673 (Object context menu does not fit anymore, scroll is not available as well)
  *   #3679 (Effective rights calculation walks group tree once per group, slow with thousands of nested groups)
  *   #3699 (Decommissioned state is lost when node leaves maintenance mode (leaveMaintenanceMode restores pre-maintenance state flags wholesale))
  *   #3709 (Table DCI last value view hides the cached table while the DCI has collection errors)
  *   #3710 (TableValueViewer downloads the whole node DCI summary on every refresh to read one DCI status)
  *   #3716 (ProcessExecutor: argument array form loses argument boundaries on Windows)
  *   #3723 (Unified AI memory store: environment, per-user and per-object memories)
  *   #3726 (nxshell: interactive shell for NetXMS server (debug console, AI assistant, NXSL, object navigation))
  *   #3752 (SNMPv3 engine ID discovery on trap port is rejected by trap credential validation, INFORMs never received)
  *   #3755 (Server crash on first start with fresh database: management node creation registers outbound tunnel before client thread pool exists)
  *   #3758 (Configuration export truncates action data to 255 characters and omits is_disabled)
  *   #3759 (Agent: external subagent loader should exit when started under user excluded from external subagent watchdog)
  *   #3761 (Agent local database upgrade 17->18 fails on NULL content_hash in agent_policy, agent runs without local database)
  *   #3762 (Expand {instance} macros in DCI tag for DCIs created by instance discovery)
  *   #3764 (DataCollection.Scheduler.RequireConnectivity ignores DCSF_UNREACHABLE: DCIs fail instead of being skipped when node and agent reachability flags disagree)
  *   #3765 (Embedded SSH terminal in nxmc (agent SSH channel relay and direct SSH over TCP proxy))

* Tue Oct 06 2026 Alex Kirhenshtein <alk@netxms.org> - 6.2.6-1
  * Box selection of elements on network maps
  * Configurable size of port boxes in port view dashboard element
  * Pie chart dashboard element can show actual values instead of percentages
  * Status indicator dashboard element uses object or DCI name as label when custom label is not set
  * Object context macros are expanded in dashboard web page element URLs; new macro form %~ URL-encodes expansion result
  * New web API endpoints for posting events and for managing mapping tables, persistent storage, and SNMP traps
  * New NXSL function FindDCIById; FindAllDCIs accepts null as node argument to search across all data collection targets
  * Server console command to recommission decommissioned node; decommissioned nodes can no longer be returned to managed state via NXSL, web API, parent object, or network discovery
  * Scheduled task operations and maintenance mode changes made from scheduled tasks are written to audit log
  * NXSL scripts run from scheduled tasks and AI assistant tools execute with user security context
  * LDAP diagnostic messages from libldap are logged on TLS and bind failures
  * File delivery policy files are hidden by default in server file store views; "Show hidden files" option added
  * Agent: user sessions on Linux are read from systemd-logind, utmp is kept as fallback
  * Agent: processes started in user sessions get environment of session user; external subagent loader no longer deletes master agent policy files at startup
  * Agent: new configuration parameter ExternalSubagentWatchdogExcludedUsers; watchdog skips sessions without logged on user
  * Agent: authentication and encryption requirements enforced for all commands; AI file operation tools restricted to configured root folder and master server
  * Windows server installer ships JSON templates; Windows client installer always runs Visual C++ runtime installer
  * Fixed issues:
  *   #805 / NX-594 (Box selection on network maps)
  *   #2328 / NX-2120 (Configurable size of boxes in port view on dashboard)
  *   #2680 / NX-2474 (Add option to show numeric value instead of % on bar chart)
  *   #3649 (Autobind can re-link an object that is being deleted, leaving a dangling child reference in containers and templates)
  *   #3651 (Interface Traffic SNMP template auto-applies together with agent template, duplicating traffic DCIs)
  *   #3652 (Windows client installer runs vcredist only when the nxshell component is selected)
  *   #3653 (DefaultDCIPollingInterval / DefaultDCIRetentionTime descriptions still say "for newly created DCI")
  *   #3654 (Changing DataCollection.DefaultDCIPollingInterval does not resync agent cache mode DCIs)
  *   #3655 (nxdbmgr -C on MS SQL creates user without rights to create tables)
  *   #3656 (Windows agent: process enumeration skips last entry, Process.Count returns 0 for newest process)
  *   #3662 (Unsynchronized read of DelegateObject object set (possible use-after-free))
  *   #3665 (NXSL scripts run from scheduled tasks and AI assistant tools have no user security context)
  *   #3666 (NXSL function SQLQuery leaks database connection on every call)
  *   #3668 (missing label for dci in Status indicator)
  *   #3669 (Feature Request: Expand Object Context Macros in Dashboard Web Page Elements)
  *   #3670 (No size check on agent certificate mapping data, node save fails with 'value too long for type character varying(500)')
  *   #3672 (Agent certificate mapping by public key overflows varchar(500) and breaks node persistence)
  *   #3674 (Linux agent reports no user sessions on hosts without utmp (Debian 13, systemd 257))
  *   #3675 (Agent: CMD_AI_EXECUTE_TOOL and CMD_AI_GET_TOOLS have no server class check and aifileops has no path restriction)
  *   #3676 (Agent: RequireAuthentication / RequireEncryption not enforced for commands handled in receiver thread)
  *   #3678 (Server crashes on login when group membership search path exceeds 256 entries)
  *   #3680 (LDAP: log libldap diagnostic message on TLS/bind failures)
  *   #3681 (Auto-link nodes on custom maps does nothing since 6.2.0)
  *   #3682 (Threshold events generated on maintenance leave are correlated to the maintenance event and skipped by EPP)
  *   #3683 (PostgreSQL driver: failed unbuffered SELECT leaves the connection busy, next unbuffered query fails with "PQsendQuery failed")
  *   #3685 (v5migrate status: "Active workers" counts queued + running objects, "Pending objects" is a stale batch snapshot)
  *   #3686 (V5 data migration worker holds a pooled DB connection for the whole object, including while paused or throttled)
  *   #3687 (Config parameter Objects.Nodes.DefaultDecommissionExpirationTime is missing on fresh installs and is never readable by the client)
  *   #3688 (NXSL NetObj::manage() bypasses the decommission guard, leaving a node that looks managed but is still scheduled for deletion)
  *   #3689 (Add server console command to recommission a decommissioned node)
  *   #3690 (SNMP GET: noSuchObject/noSuchInstance returned as empty value instead of unsupported (regression since 6.0.0))
  *   #3691 (Zone deletion removes credential tables by object ID instead of zone UIN, leaves ssh_credentials)
  *   #3692 (Object deletion leaves rows in dashboard_associations, object_ai_data, port_stop_list, cluster_resources, radios, dci_delete_list)
  *   #3694 (DCTable deletion skips dct_threshold_instances; DCI deletion never cleans cond_dci_map)
  *   #3695 (Discovery re-manages unmanaged node via Node::changeIPAddress() (sets status directly, bypassing setMgmtStatus))
  *   #3696 (nxdbmgr upgrade 61.35->61.36 fails on PostgreSQL: GetDataCollectionTargets() selects from 7.0-only tables)
  *   #3700 (Status poll re-manages individually unmanaged interfaces and network services on network path problem (resetStatus bypasses setMgmtStatus))
  *   #3704 (MIB DISPLAY-HINT: multi-octet "d" fields are rendered one octet at a time, and separators are emitted before the field instead of after)
  *   #3705 (Decommission with "Clear IP addresses" leaves node in address index: former IP reported as "already in use" until server restart)
  *   #3706 (DCI deleted while busy (collection or instance discovery) is never deleted from database)
  *   #3707 (Web client: downloads fail silently for file names outside Latin-1 (Content-Disposition not encoded))
  *   #3708 (netxmsd crash: CMD_GET_DCI_VALUES on table DCI without last value dereferences null table)
  *   #3711 (Scheduled tasks created from client (incl. scheduled maintenance) are not written to audit log)
  *   #3712 (SYS_MAC_ADDR_CHANGED: interfaceName parameter missing for pseudo-interface)
  *   #3714 (Show hidden files toggle for server file store; hide file delivery policy files by default)
  *   #3715 (ProcessExecutor: no bounds check on argv[256] when building child argument list)
  *   #3718 (Agent: external subagent loader deletes master agent policy files at startup)
  *   #3719 (Agent: option to exclude user accounts from external subagent watchdog)
  *   #3720 (Windows server installer does not ship JSON templates)
  *   #3721 (MSSQL template has no auto-apply filter)
  *   #3722 (null node in FindAllDCIs)
  *   #3724 (Agent: external subagent watchdog stops at first session even if nobody is logged on to it)
  *   #3725 (NXSL: sometimes 'while' loop compiled incorrectly)
  *   #3733 (nxreportd ignores ReportingServer.ResultsRetentionTime (misspelled property name in housekeeper))
  *   #3734 (Delayed incident creation from EPP drops description and truncates text at semicolons)
  *   #3735 (Isolation forest anomaly detection looks back seconds instead of days (Timestamp unit mismatch in IsAnomalousValue))
  *   #3736 (Formatted DCI value has a space between multiplier prefix and unit ("2.31 Gi B"))
  *   #3737 (AI anomaly profiles are regenerated every second day: 24 h cooldown equals the daily task period)
  *   #3738 (Asset management: unique attribute check rejects writing the asset's own current value)
  *   #3739 (Asset management: date attribute validation accepts invalid dates (isValidDate logic inverted))
  *   #3740 (Oxidized module: backup timestamps ignore the UTC offset reported by Oxidized)
  *   #3741 (LLM provider type openai falls back to Ollama URL and model when URL/Model are omitted)
  *   #3742 (AI tasks keep running after their owner's account is disabled)
  *   #3743 (netsvc: TLS.Certificate.* option list starts at the StartTLS protocol argument)
  *   #3746 (OTLP event forwarder: dropped events are not reflected in forwarder counters and status)
  *   #3747 (AI: task prompt lacks opening <instructions> tag; show ai providers reports Mistral as Ollama)
  *   #3748 (nxshell samples call removed method getAllChilds())

* Mon Sep 14 2026 Alex Kirhenshtein <alk@netxms.org> - 6.2.5-1
  * New network device drivers for Arista and Mellanox switches, and for Dell OS10 and Force10 (FTOS) switches
  * New web API endpoints for pushing DCI values, getting the last value of table DCIs, and deleting objects; nodes' primary host name or IP address can be changed via web API
  * Web API requests are handled by a thread pool (size is configurable, default 16) instead of a single thread
  * Weather subagent: added Bright Sky provider (DWD open data for Germany)
  * Unnecessary trailing zeros are removed from formatted fractional values
  * Event processing policy editor opens large rule chains faster
  * Data collection scripts are no longer restricted by Scripts.RestrictWriteAccess
  * Windows installers bundle OpenSSL 3.5 LTS instead of 3.0.x, which has reached end of life
  * Fixed issues:
  *   #2854 / NX-2651 (Driver support for Arista and Mellanox switches - Port View is Blank)
  *   #3423 (New network device driver: Dell Networking OS10 / Force10 (FTOS) switches)
  *   #3542 (nxdbmgr upgrade to 62.25 overwrites customized interface event messages)
  *   #3550 (Editing attributes of LDAP-synced users: silently overwritten on next sync)
  *   #3575 (Object deletion: removeDCI option is mutable between request accept and worker execution)
  *   #3609 (WebAPI: collected table DCI data is not reachable)
  *   #3610 (Value cache placeholder (empty value, timestamp 1 ms) reported as collected value in current-values)
  *   #3612 (AI assistant function ask-user-choice always fails: tool schema declares every parameter as string)
  *   #3613 (Web API endpoints for delete objects and modify object primaryName/ipaddress)
  *   #3615 (Critical BUG: system crash while create json obj in EEP->action->script)
  *   #3616 (Web API for pushdci)
  *   #3617 (NXSL JsonArray set()/insert() silently succeed on out-of-range index)
  *   #3618 (Connection history generates MAC events for interfaces rejected by Hook::CreateInterface)
  *   #3619 (Scripts.RestrictWriteAccess blocks agent command execution in script-origin DCIs with no per-DCI override)
  *   #3620 (Denied call under Scripts.RestrictWriteAccess surfaces as an unrelated NXSL error, and the parameter description understates its scope)
  *   #3622 (nxmc: create rule editor content lazily in the event processing policy editor)
  *   #3623 (Rack images crash the web client)
  *   #3630 (File manager subagent ignored read-only restriction for file permission change and move operations)
  *   #3631 (Remove trailing zeros if more than 2)
  *   #3634 (Physical container rebinding is not serialized; rapid placement changes can leave the object tree on a stale container)
  *   #3635 (Weather subagent: Bright Sky provider (DWD open data for Germany))
  *   #3636 (Null dereference from unvalidated client input: delegate object in getLastValuesByDciId, element index in DashboardBase)
  *   #3637 (Server crash: MySQL/MariaDB drivers alloca the whole field length, overflowing the thread stack on large image library entries)
  *   #3638 (AI assistant: questions asked from a delegated skill never reach the user and time out)
  *   #3639 (Network discovery discards the SNMP credentials it found; every discovered node is created with community "public")
  *   #3640 (Built-in SNMP agent reads SNMP.Agent.Community, but the configured parameter is SNMP.Agent.CommunityString)
  *   #3641 (Management console: scrollable dashboards leak a ControlListener on every rebuild, UI thread ends up in a layout loop after hours)
  *   #3642 (WebAPI: all REST requests are serialized on a single libmicrohttpd thread)
  *   #3643 (Move bundled OpenSSL in Windows installers from 3.0.x (EOL) to 3.5 LTS)

* Wed Sep 02 2026 Alex Kirhenshtein <alk@netxms.org> - 6.2.4-1
  * Server provides native MCP (Model Context Protocol) endpoint, replacing standalone Java MCP server
  * Agent-side data collection using Nagios-compatible monitoring plugins via ExternalCheck configuration option
  * Generic weather subagent with support for multiple providers (MET Norway and Open-Meteo)
  * New network device drivers for Aruba CX switches and Cisco Catalyst 9800 wireless controllers
  * MQTT subagent supports instance discovery, wildcard topics, and parameterized metrics in extractors
  * MQTT topic payloads are no longer truncated at 255 bytes
  * Option to synchronize node names with SNMP sysName on configuration poll
  * Dashboards can be shared via anonymous public access links
  * Network maps show link details on mouse-over
  * Connection point search uses LLDP/CDP peer information in addition to FDB data
  * Simplified adding multiple DCI-based or object-based checks to business services
  * Multiple conditions can be added to log viewer filters at once
  * Shift+click range selection of cells in DCI table value viewer
  * Option to show total value and change font size in pie charts
  * "Export all to CSV" action added to Interfaces view
  * Script library scripts can be provided as context to AI assistant in script editor
  * OpenTelemetry log record body exposed as event parameter
  * ICMP statistics are no longer reported for nodes without valid primary IP address
  * Fixed handling of 6-field cron expressions in recurrent scheduled tasks
  * Fixed L2 topology building on Cisco switches that provide bridge port mappings in per-VLAN SNMP contexts
  * Fixed SNMPv1 trap encoding that caused traps to be dropped by Net-SNMP receivers
  * Fixed Linux agent crash when requesting Process.\* metric with "average" aggregation for non-existent process
  * Fixed double-counting of shared memory in Process.MemoryUsage with "sum" aggregation causing false memory alarms
  * Fixed memory leak in management client
  * Fixed housekeeper and v5 data migration stall when throttle watermarks are set to 0
  * Fixed inverted "disable 802.1x status poll" node polling property
  * Fixed vendor detection and management interface reporting in generic Cisco driver
  * Fixed issues:
  *   #1279 (DCI table value viewer: Shift+click range selection of cells)
  *   #3082 / NX-2880 (Add multiple conditions to log viewer filter at once)
  *   #3257 (Do not report ICMP statistics for nodes without valid primary IP address)
  *   #3262 (Topology.DefaultDiscoveryRadius ignored for network maps saved by pre-5.1 clients (radius stored as 65535))
  *   #3413 (Huawei V-STP bridge ID equals master chassis' own base bridge address, contradicting getStpBridgeId() assumption)
  *   #3422 (New network device driver: Aruba CX (AOS-CX) switches)
  *   #3479 (Cisco L2 topology: FDB is read per-VLAN but bridge ports are read in the default SNMP context, so ifIndex resolves to 0)
  *   #3525 (6-field cron expression on recurrent scheduled tasks almost never fires (seconds field always matched))
  *   #3529 (Replace standalone Java MCP server with native MCP endpoint in server (mcp module))
  *   #3531 (Web client: node stays attached to the cursor after dragging past the viewport edge)
  *   #3532 (Web client: "Save map image to file" does nothing)
  *   #3533 (WebAPI returns 415 for bodyless POST requests without Content-Type header)
  *   #3536 (MAC Address web ui bugs)
  *   #3538 (Housekeeper throttle watermarks of 0 permanently stall housekeeper and v5 data migration)
  *   #3539 (ConfigWriteStr treats a failed existence query as "variable does not exist" and silently loses the write)
  *   #3540 (nxdbmgr upgrade: stale TimescaleDB extension version reported as an unrelated SQL failure)
  *   #3543 (NXSL: PostEventEx return value lost; origin argument rejects OPENTELEMETRY)
  *   #3551 (Memory leak - nxmc jar client (tested on windows))
  *   #3553 (pie chart - add total % and change font size)
  *   #3558 (PostgreSQL process template raises false memory alarm — Process.MemoryUsage(...,sum) double-counts shared memory)
  *   #3559 (MQTT subagent silently truncates topic payload at 255 bytes)
  *   #3560 (MQTT extractors: wildcard topics with instance discovery)
  *   #3561 (MQTT extractors: parameterized metrics ($1 placeholders) documented but not implemented)
  *   #3563 (Network map: show link details on mouse-over)
  *   #3564 (Agent-side data collection via Nagios-compatible monitoring plugins (ExternalCheck))
  *   #3567 (OpenTelemetry log record body not exposed as event parameter)
  *   #3569 (WebAPI object handlers ignore EDIT\_COMMENTS, EDIT\_RESP\_USERS and the template-parent READ exception)
  *   #3570 (Generic weather subagent with multiple providers (MET Norway) and Open-Meteo commercial API support)
  *   #3571 (Unbounded alloca over ACL size in AccessList::getUserRights and SaveGraph)
  *   #3573 (WebAPI: path placeholder object IDs parsed with base 0 and no end-pointer check)
  *   #3574 (FormatISO8601Timestamp() dereferences NULL for pre-1970 timestamps on builds without gmtime\_r)
  *   #3576 (libnxsnmp: SNMPv1 traps encoded with INTEGER time-stamp and wrong enterprise OID, dropped by Net-SNMP receivers)
  *   #3577 (Float DCI values between 0 and 1 displayed as raw six-decimal string)
  *   #3578 (Linux agent crashes when requested Process.\* metric for non-existent process and 'average' aggregate)
  *   #3579 (ReadWebsocketFrame corrupts payload of unmasked non-data frames (uninitialized mask))
  *   #3580 (Connection point search ignores LLDP/CDP peer data in node overview and IP address search)
  *   #3581 (Objects.Nodes.SyncNamesWithDNS has no effect unless Objects.Nodes.ResolveNames is disabled)
  *   #3585 (snmp traps filter doesnt work)
  *   #3589 (Object tool translations for region-qualified language codes (zh\_TW, pt\_BR) never resolve at runtime)
  *   #3593 (nxmc on Windows: "unhandled exception (NoClassDefFoundError: org/netxms/bridge/Platform)" on exit)
  *   #3595 (Vendor field is not populated for nodes with CISCO-GENERIC driver)
  *   #3596 (Missing "Export all to CSV" action in Interfaces view)
  *   #3597 (Simplify adding multiple DCI-based or object-based checks to business service check list)
  *   #3598 (Management interface reported as front panel port on stackable Cisco switches (CISCO-GENERIC driver))
  *   #3599 (Implement driver for Cisco C9800 wireless controllers)
  *   #3600 (Sync node name with SNMP sysName on configuration poll)
  *   #3601 (NXSL: FindAlarmById() and FindAlarmByKey() return alarm with empty relatedEvents)
  *   #3603 (AI assistant sidebar: provide script library script as context in script editor)
  *   #3605 (Node polling property "disable 802.1x status poll" is inverted)
  *   #3606 (Add "Enable public access" (anonymous access link) for dashboards)

* Sun Aug 09 2026 Alex Kirhenshtein <alk@netxms.org> - 6.2.3-1
  * Single-use authentication tokens
  * Self-service dialog for managing own authentication tokens
  * Authentication token value is returned only in response to token creation request and is no longer exposed in token listings
  * Microsoft Teams notification driver reworked to send notifications to Workflows (Power Automate) webhook URLs
  * OTLP receiver accepts JSON-encoded OTLP/HTTP payloads
  * Wake-on-LAN packets can be sent to managed nodes via web API and NXSL
  * Option to disable credentials check for incoming SNMP traps
  * Added NXSL methods for setting SNMP trap credentials
  * Number of agent connection retries is now configurable
  * Chart Y axis range and gauge value fields accept K, M, G, and T multiplier suffixes
  * Incidents view can hide closed incidents
  * "Go to object" action added to package deployment jobs, agent tunnels, scheduled tasks, and user support application notification views
  * D-Link driver uses ifDescr as primary source for assigning interface physical location
  * Fixed stack buffer overflows in LLDP topology processing and SNMP OID conversion that could crash the server
  * Fixed access control bypass when reading closed incidents
  * Fixed data collection configuration not being updated on agents working in cache mode
  * Fixed template exclusion groups not being enforced on configuration poll auto-apply and in NXSL applyTemplate
  * Fixed business service status calculation ignoring service's own checks
  * Fixed failed package installation being reported as completed
  * Fixed WMI subagent failing all queries after the first one in agent lifetime
  * Fixed agent hang on shutdown when agent extension is configured
  * Fixed critical events being dropped by wineventsync severity filter
  * Fixed spikes in Windows System.IO.\* total metrics when physical disk drops out of collection
  * Fixed user inactivity timeout logging out actively working users in web console
  * Fixed excessive column repacking that slowed down grid views in Windows desktop client
  * NXSL Unicode case folding is now locale-independent
  * Fixed issues:
  *   #1301 / NX-1091 (D-Link stack driver and ports)
  *   #3224 (Update Microsoft Teams Notification Driver to Support Workflows/Power Automate)
  *   #3252 (Y axis range in chart properties should support K, M, G, T suffixes)
  *   #3347 (Agent's data collection elements for cache mode not getting updated)
  *   #3389 (Newly created event template is not saved in log parser policy)
  *   #3415 (ClassCastException when opening bar/pie chart from DCI editor)
  *   #3418 (Grid views repack columns on every refresh, causing constant repaint and slowdown on Windows desktop client)
  *   #3428 (Line chart ignores configured time period on first open, shows last hour until refresh)
  *   #3432 (Unvalidated netmask from node creation request passed to pseudo-interface (np.cpp:293))
  *   #3467 (Allow setting SNMP trap credentials in bulk (NXSL binding))
  *   #3472 (Narrow string literals passed to StringBuffer::append() silently become "true" (breaks notification digest and alarm AI prompts))
  *   #3474 (Failed package installation can be reported as completed (uninitialized variable in PackageDeploymentJob::execute))
  *   #3475 (Node::getMetricFromSmclp() validates wrong variable, returns garbage when value is on last line)
  *   #3476 (memset on non-trivially copyable WaitQueueWaiter in MsgWaitQueue)
  *   #3482 (OTLP receiver rejects JSON-encoded OTLP/HTTP payloads)
  *   #3483 (NXSL Unicode case folding silently degrades to ASCII when process environment has no locale)
  *   #3485 (Server crash (SIGSEGV): stack buffer overflow in LLDP topology processing (BinToStr into fixed buffers))
  *   #3489 (Option to disable incoming SNMP trap credentials check)
  *   #3490 (Agent hangs on shutdown if agent extension is configured)
  *   #3492 (Access check bypassed when reading closed incidents via NXCP)
  *   #3493 (Single-use authentication tokens)
  *   #3495 (Stack buffer overflow in SnmpConvertOIDToText: bufferSize is never enforced, crashes server during instance discovery)
  *   #3496 (Self-service UI for managing own authentication tokens)
  *   #3497 (Authentication token values exposed in token listings until server restart)
  *   #3499 (WebAPI rejects all internal object tools, but none of them need a client)
  *   #3500 (Table views lose declared sort direction on first open (restoreTableViewerSettings defaults to SWT.UP))
  *   #3501 (WMI subagent: all WMI.Query metrics fail after first query in agent lifetime (CoInitializeSecurity called per query))
  *   #3502 (Configurable number of agent connection retries)
  *   #3503 (WinNT subagent: System.IO.\* total metrics spike when a physical disk drops out of the per-second aggregate)
  *   #3504 (AI provider Temperature/TopP parsed as integers, fractional values truncate to 0)
  *   #3505 (wineventsync: Critical events dropped by default severity mask (0xFF vs 0x100))
  *   #3506 (Stale help texts: nxmibc default output file, nxtool encryption policy default, nxdbmgr reset-system-account)
  *   #3507 (ping subagent: Don't Fragment option comparison inverted in target parsing)
  *   #3508 (SIGSEGV in NXSL\_NetworkPathClass::getAttr during class attribute enumeration)
  *   #3509 (Password complexity subsequence check misses last alphabet window (XYZ/xyz not rejected))
  *   #3510 (Typo in MIB walk DCI creation action: "Create data collection tiem...")
  *   #3511 (DB metadata drift: 2FA config vars missing from setup.in, IntruderLockoutTime units, stale SYS\_TABLE\_THRESHOLD\_DEACTIVATED description)
  *   #3512 (oracle subagent: Oracle.ASM.DiskGroups list always empty (tag pattern references nonexistent STATUS column))
  *   #3513 (java subagent: JVMOptions config parameter is parsed but never passed to the JVM)
  *   #3514 (vmgr subagent: wrong values from several metrics (CPU.Time returns vCPU count, Memory.UsedPrec always 0/100, MaxCount semantics, "Unkonown" literals))
  *   #3515 (libnxlp: <logName> in agent-side Windows event log parser rule dereferences null)
  *   #3516 (ping subagent: Icmp.MinPingTime and Icmp.Cumulative{Min,Max}PingTime all return last-minute maximum RTT)
  *   #3517 (SYS\_TEMPLATE\_AUTOREMOVE event parameters are swapped (template posted as node, node as template))
  *   #3518 (Template exclusion groups not enforced on configuration-poll auto-apply path (or NXSL applyTemplate))
  *   #3519 (Console scan command: zone and proxy keywords assign each other's values)
  *   #3520 (webapi openapi.yaml: historicalDataType value mapping description is inverted)
  *   #3521 (Add option to hide closed incidents in Incidents view)
  *   #3523 (Business service parent state recomputed from children only, ignoring its own checks)
  *   #3524 (Agent metric registration oddities: System.CPU.Usage5.Idle5(\*), Solaris MemoryDevice.MaxSpeed type)
  *   #3526 (Web console: inactivity timeout logs out actively working users)
  *   #3527 (Add "Go to object" context menu action to Package Deployment Jobs and other configuration views)
  *   #3528 (nxdbmgr check cannot create missing object\_properties rows - INSERT references dropped is\_system column)
  *   #3535 (Interface Traffic Agent 32-bit template: system tag says bytes, stored value is bits — utilization 8x too high)

* Mon Jul 27 2026 Alex Kirhenshtein <alk@netxms.org> - 6.2.2-1
  * Added subagent for reading electricity grid data (including carbon intensity) from ENTSO-E Transparency Platform
  * Added subagent for reading weather and solar forecast data from open-meteo.com
  * Device configuration backup support for HPE ProCurve, HPE Comware, and Aruba switches
  * New "scripted gauge" dashboard element
  * Agent checks available disk space before starting upgrade
  * Number of attempts to deploy a software package is now limited
  * Agent connect timeout on the server side is now configurable
  * Number of crash dumps kept on disk can be limited
  * File manager improvements: folders expand on double-click, view state preserved on manual refresh
  * Fixed remotely triggerable stack buffer overflow, heap over-read, and memory leak in NTCB module packet parser
  * Fixed authenticated memory corruption in client session (CMD\_MODIFY\_NODE\_DCI)
  * Fixed agent communication freeze caused by socket descriptor reuse race in communication channel close
  * Fixed thread pool starvation that could make agent unresponsive when all worker threads are blocked
  * Fixed deadlock in logwatch subagent
  * Fixed creation of duplicate ::/64 subnets on every configuration poll
  * Updated bundled libcurl in Windows installers to 8.21.0 (fixes CVE-2026-8927)
  * Fixed issues:
  *   #3277 (Limit number of attempts to deploy a software package)
  *   #3388 (NXSL DateTime: fields not normalized after change; out-of-range month breaks formatting)
  *   #3390 (Web UI: "Restart agent" button in agent restart notification throws "display must not be null")
  *   #3392 (logwatch subagent deadlock)
  *   #3393 (Unable to query Table DCI columns when using source node override)
  *   #3394 (Make interface class SetPeer method available through API)
  *   #3396 (Expand folders in File Manager on double-click)
  *   #3397 (ENTSO-E Transparency Platform subagent for grid carbon-intensity data)
  *   #3398 (Update bundled libcurl.dll in Windows installers to 8.21.0 (CVE-2026-8927))
  *   #3400 (Map tile cache not invalidated when tile server URL changes (stale/missing tiles))
  *   #3401 (File manager view should preserve state on manual refresh)
  *   #3402 (Package deployment manager loads all jobs into memory at startup regardless of status)
  *   #3403 (nxmc: external browser never opens on macOS)
  *   #3405 (nxmc: unhelpful error when client and server protocol versions differ)
  *   #3407 (ai\_task\_execution\_log is never cleaned by housekeeper (unbounded growth))
  *   #3408 (open-meteo.com subagent for weather/solar forecast data)
  *   #3410 (Default zone (object ID 4) is never persisted, loadCommonProperties() fails on every startup)
  *   #3411 (SQL error when creating new node on Oracle DB)
  *   #3414 (Agent connections freeze until server restart due to socket descriptor reuse race in comm channel close)
  *   #3419 (Summary table selector should show menu path if title is empty)
  *   #3420 (Per-tag debug level specified from command line should override level specified in config file)
  *   #3421 (Add device configuration backup support to HPE/Aruba drivers (ProCurve, Comware, ArubaOS))
  *   #3424 (nxsl: Data stack underflow)
  *   #3426 (Create limit for crash dumps)
  *   #3427 ("Cannot start Java application" when exiting Management Client on Windows)
  *   #3430 (Missing "Go to object" from object query table as a Dashboard element)
  *   #3431 (Make agent connect timeout configurable)
  *   #3433 (Check free space on file system before agent update)
  *   #3436 (Thread pool does not grow when all workers are blocked; agent becomes unresponsive on COMM pool starvation)
  *   #3438 (False "system restart detected" in status poll forces interface resync, bypassing disabled configuration poll)
  *   #3440 (FindRemoteAccessPoint() called with chassis ID subtype instead of chassis ID)
  *   #3441 (Node can be reported as its own root cause when interface peer resolves to the node itself)
  *   #3443 (Config import silently turns EPP rule into catch-all when referenced event template is missing)
  *   #3445 (SPARC: object index forEach stops after first element (enumeratorWrapper discards callback result))
  *   #3446 (Client session: indeterminate mapId/mapIndex/mapCount in CMD\_MODIFY\_NODE\_DCI (authenticated memory corruption))
  *   #3449 (Stop and restart of external subagent process does not stop loaded subagents correctly)
  *   #3450 (Race condition in external subagent request ID generation)
  *   #3451 (NTCB module: remotely triggerable stack buffer overflow, heap over-read and unbounded leak in packet parser)
  *   #3452 (libethernetip: CIP byte order, unaligned reads, and truncated Identity serial number)
  *   #3453 ("Hide in view mode" option missing for table DCIs)
  *   #3455 (Scripted gauge dashboard element)
  *   #3456 (FileDeliveryPolicy with empty content logs "XML parser error ... no element found" on every config poll)
  *   #3457 (getPerfTabDCIList: getPerfTabSettings() != nullptr guard is always true)
  *   #3460 (MikroTik driver advertises HostMib.Memory metrics that getMetric cannot serve)
  *   #3461 (Network map layout changes are not saved until another action is performed)
  *   #3462 (Incorrect layout option selection when opening a Network Map)
  *   #3463 (Duplicate ::/64 subnets created on every configuration poll)
  *   #3465 (nxmc: -server= cannot carry an IPv6 address with a port)
  *   #3468 ("Use server time zone" option is not applied on management client startup)

* Tue Jul 07 2026 Alex Kirhenshtein <alk@netxms.org> - 6.2.1-1
  * Added NXSL method Node::setVNCPassword() to set VNC password
  * Support for environment files in agent configuration; potentially sensitive environment variables are masked in configuration dump
  * Added internal metrics for measuring traffic between server and agents
  * Improved external subagent watchdog on Windows (reconciles orphaned and duplicate subagent processes)
  * File delivery policy editor allows creating multiple nested folders at once
  * Cisco performance template displays environmental component status as readable text
  * Oracle and PostgreSQL monitoring templates no longer auto-unbind when the database is temporarily unreachable
  * Fixed information disclosure (IDOR) in topology endpoints of web API
  * Fixed privilege escalation via scheduled-task create/update in web API
  * Fixed authenticated denial-of-service issues in web API (self password change) and NXCP (CMD\_RESOLVE\_DCI\_NAMES)
  * Fixed issues:
  *   #2918 / NX-2715 (Add internal metrics to measure traffic between server and agents)
  *   #3206 (Tools perspective views missing in nxmc on Raspberry Pi)
  *   #3256 (Spikes of uncorrelated interface down events when a zone has multiple proxies and one becomes unreachable)
  *   #3282 (nxmc: local command object tools not executed on host under Flatpak)
  *   #3296 (Custom attribute table not scaled to width of user properties window)
  *   #3307 (Metric selector for agent metrics not working on sensor with gateway node set)
  *   #3351 (Special way to store secrets in agent configuration file)
  *   #3356 (DCI mapping table reference is lost when configuration is exported and imported on another server)
  *   #3357 (Cisco performance template: display environmental component status as readable text)
  *   #3358 (Oracle and PostgreSQL monitoring templates auto-unbind when the database is unreachable)
  *   #3359 (Database upgrade to 62.13 fails: stock image files removed by package upgrade before migration)
  *   #3360 (Database export does not include module-specific metadata entries)
  *   #3361 (Server time displayed in UTC instead of server timezone for numeric timezone abbreviations)
  *   #3366 (Query web services access right not set on upgrade for Admins group)
  *   #3367 (Cannot invoke ImageDataFactory: session-bound image used for decorated user icons in web UI)
  *   #3368 (External subagent watchdog restarts still-initializing subagents, spawning duplicate instances on Windows)
  *   #3370 (External subagent watchdog: reconcile orphaned/duplicate subagent processes across master restart and config changes on Windows)
  *   #3371 (WebAPI: scheduled-task create/update bypasses per-handler access rights)
  *   #3372 (WebAPI: null-pointer dereference in self password change crashes netxmsd)
  *   #3375 (WebAPI: topology endpoints leak metadata of objects the caller cannot read)
  *   #3376 (Client session: unbounded allocation and missing NULL check in CMD\_RESOLVE\_DCI\_NAMES)
  *   #3378 (Create NXSL method to set VNC password)
  *   #3379 (Option to add multiple folders in file delivery policy at once separated by '/')
  *   #3380 (Template import silently drops table DCIs due to JSON key case mismatch)
  *   #3381 (Columns readjusted one by one on Windows so tables appear to flicker)
  *   #3386 (Database initialization fails on Oracle with ORA-01704: stock image INSERT literals too long)

* Mon Jun 29 2026 Alex Kirhenshtein <alk@netxms.org> - 6.2.0-1
  * OpenTelemetry (OTLP) support: ingestion of logs, plus export of events and metrics to OTLP endpoints
  * Network maps can be displayed on a geographic world map
  * Real-time graphs
  * Tiered DCI data aggregation (hourly and daily aggregates)
  * Graphs are drawn progressively while historical data is still loading
  * 95th percentile lines and time markers on history graphs
  * 3D view for racks
  * Object tools are available on access points, sensors, and interfaces
  * Localization support for object tools
  * LLDP information access via NetXMS agent on nodes with lldpd
  * Access to action execution log and notification log requires separate access rights
  * Read-only access right for credential visibility
  * Debug console 'exec' command will only execute scripts from pre-configured locations
  * Local user passwords hashed with argon2id instead of SHA-256
  * Direct upgrade from versions before 2.1.0 is no longer possible
  * New subagent for monitoring Microsoft SQL Server
  * Consistent configuration format and unified database list across all database subagents
  * Prometheus/OpenMetrics endpoint scraping in prometheus subagent
  * Generic JSON-over-TCP protocol for building agent extensions
  * Added postgres monitoring template
  * Added monitoring templates for Microsoft SQL Server and VMware vCenter
  * AI assistant has access to EPP and can create, modify, and delete rules
  * AI assistant can build dashboards
  * Added driver for Fortinet FortiSwitch series
  * Crash dump generation on Windows no longer relies on Google Breakpad
  * Fixed issues:
  *   #81 (Line Charts From Dashboard Elements)
  *   #419 / NX-213 (DCI data aggregation)
  *   #549 / NX-343 (Relative time filters in logs)
  *   #780 / NX-569 (Network maps on world map)
  *   #812 / NX-601 (VMWare alarms from SNMP traps)
  *   #872 / NX-661 (Zoom network maps with mouse wheel)
  *   #931 / NX-720 (95th percentile lines on graphs)
  *   #1002 / NX-792 (Push all related objects to connected users when ACL changed)
  *   #1063 / NX-853 (Draw graph while it is being loaded)
  *   #1084 / NX-874 (Show reconciliation status and progress in GUI)
  *   #1118 / NX-908 ("Source node" setting for DCIs is not exported)
  *   #1128 / NX-918 (Markers on graphs)
  *   #1299 / NX-1089 (Peer interface IP)
  *   #1477 / NX-1267 (Object Tools Icons - Pick from Image Library)
  *   #1708 / NX-1498 (MySQL subagent: databases autodiscovery)
  *   #1783 / NX-1573 (Real-time graphs)
  *   #1921 / NX-1711 (If node name is IP address and netxms detects IP address change, amend node name to the new IP address)
  *   #2014 / NX-1804 (No error messages for SNMP node status/configuration/topology poll, if proxy for that node is down)
  *   #2015 / NX-1805 (Add NXSL support for setting SNMP credentials)
  *   #2122 / NX-1913 (Ability to download files from Agent Policies)
  *   #2150 / NX-1941 (Clean up database monitoring configuration format)
  *   #2217 / NX-2008 (Object tools in switch port context)
  *   #2363 / NX-2155 (Feature Request - Expand All Child Containers)
  *   #2425 / NX-2218 (ACL for Action Execution log and Notification log)
  *   #2519 / NX-2313 (Log parser for log files when new record is not ended in new line character)
  *   #2631 / NX-2425 (Object Tools on interfaces)
  *   #2686 / NX-2480 (Add ability to schedule polls from NXSL)
  *   #2780 / NX-2577 (Create standard template for MS SQL server monitoring)
  *   #2784 / NX-2581 (Create templates for vcenter monitoring with help of pyvmomi)
  *   #2802 / NX-2599 (Add ability to terminate Windows sessions from User Session tab)
  *   #2881 / NX-2678 (Add special column for SNMP table DCI that would contain instance part of OID)
  *   #2896 / NX-2693 (delete DCI method)
  *   #2949 / NX-2746 (Separate OS platform name from agent platform name)
  *   #3011 / NX-2809 (Add OAuth to SMTP notification channel driver)
  *   #3023 / NX-2821 (Add support for 802.1x from custom OID for Huawei)
  *   #3068 / NX-2866 (Object query in dashboard should take column definitions from metadata if no columns are defined)
  *   #3094 / NX-2893 (Last value request for DCI in error state should return error indicator instead of last known good value)
  *   #3138 (Web service query tool)
  *   #3141 (Method for manually setting peer interface for interface class in NXSL)
  *   #3178 (Interface to lldpd in Linux agent)
  *   #3179 (Add configurable list of allowed sources for "exec" in debug console)
  *   #3180 (Use mapping tables to provide display value for DCIs)
  *   #3183 (Use SNMP MIB enum values when displaying DCI value)
  *   #3185 (Make configurable automatic column resize in table views)
  *   #3191 (Use restrictive security context for NXSL scripts that semantically should not modify anything)
  *   #3201 (Add NXSL methods to set node postal address)
  *   #3203 (Drop pre-2.1 database upgrade path from nxdbmgr)
  *   #3204 (Move idata/tdata table creation from metadata rows to code)
  *   #3210 (Add RADIUS Access-Challenge 2FA flow)
  *   #3217 (Subnet Scan Window for Adding Nodes)
  *   #3218 (Allow agent upgrade via packages without requiring full MasterServers access)
  *   #3221 (MSSQL Monitoring Subagent)
  *   #3227 (Add generic JSON-over-TCP integration protocol support)
  *   #3241 (Harmonize object tool icons with image library (use UUID reference instead of embedded blob))
  *   #3242 (Add support for mongodb C driver version 2.2.2 (2.x?))
  *   #3243 (Add localization option to object tools)
  *   #3254 (Add speed parameter to SYS_IF_DOWN and SYS_IF_UP events)
  *   #3258 (Generate event on server startup if background upgrade is pending)
  *   #3261 (NXSL object methods for accessing DCI objects and values)
  *   #3263 (Generate event when SNMP traps are not accepted due to incorrect credentials)
  *   #3265 (Change color of disabled EPP rules)
  *   #3266 (DataCollection.TemplateRemovalGracePeriod server configuration variable should have units)
  *   #3268 (Use regex and Multiple match checkboxes not set when adding instance prototype to context dashboard)
  *   #3280 (Object tools of type AGENT_LIST / AGENT_TABLE / SNMP_TABLE silently ignore input fields and don't expand macros)
  *   #3281 (Add Oracle.Databases list parameter to Oracle subagent)
  *   #3286 (SQL errors after in-place database conversion to TimescaleDB)
  *   #3287 (Interfaces show as [0] in FDB tab of Fortiswitch)
  *   #3288 (Provide a consistent database-list parameter across all database subagents for unified instance discovery)
  *   #3292 (Add OpenTelemetry (OTLP) logs ingestion to the OTLP module)
  *   #3293 (AI log tools (aitools/logs.cpp) use stale EventOrigin numbering, mislabel/mismatch origins)
  *   #3295 (Add object access right for read-only credential visibility (READ_CREDENTIALS))
  *   #3297 (New EPP action for changing LOG flag for event)
  *   #3301 (Pluggable event forwarding framework (generalize FORWARD_EVENT into named drivers))
  *   #3302 (OpenTelemetry (OTLP) event forwarder — export NetXMS events as OTLP logs)
  *   #3303 (Allow server modules to register performance data storage (PDS) drivers in core)
  *   #3304 (OpenTelemetry (OTLP) metrics export via module-registered PDS driver)
  *   #3305 (SWT UI thread stuck in column-packing when applying a template)
  *   #3308 (Add NXSL access to node L2 network path information)
  *   #3310 (OTLP metric selector — server-side catalog of observed metrics for DCI configuration)
  *   #3311 (3D view for racks)
  *   #3313 (DCI summary table editor: no UI control for "Multiple instances" (MULTI_INSTANCE) flag)
  *   #3314 (Prometheus/OpenMetrics endpoint scraping in prometheus subagent)
  *   #3317 (TSDB:  "connection_history" is not a hypertable or a continuous aggregate)
  *   #3319 (Agent metrics and instance discovery not working on collector and circuit)
  *   #3321 (Add support for nxencpasswd passwords to oxidized module)
  *   #3322 (logwatch subagent not picking LSI Storage Authority win event log events)
  *   #3323 (Tools -> Agent Explorer and MIB explorer have close button, restored on restart)
  *   #3324 (Show and parse human readable time in server action timers)
  *   #3325 (Add processing metadata to events)
  *   #3328 (Solaris/SPARC: object classes packed because Studio 12.6 ignores #pragma pack() reset → SIGBUS)
  *   #3329 (libnxlp: uninitialized LogParser::m_useSnapshot when parser XML has no <file> element (Windows))
  *   #3331 (netxmsd crash: unbounded maskBits in AdjustSubnetBaseAddress causes OOB write on IPv6 subnet overlap)
  *   #3332 (Subnet::setCorrectMask not zoning-aware: corrupts subnet address index in zoning mode)
  *   #3333 (Oxidized historical backup retrieval returns latest config for every version)
  *   #3335 (Oracle subagent: adopt canonical connection terminology and config schema (#3288))
  *   #3336 (MySQL subagent: adopt canonical connection terminology and config schema (#3288))
  *   #3337 (PostgreSQL subagent: adopt canonical connection terminology and config schema (#3288))
  *   #3338 (MongoDB subagent: adopt canonical connection terminology and config schema (#3288))
  *   #3339 (DB2 subagent: adopt canonical connection terminology and config schema (#3288))
  *   #3340 (Informix subagent: adopt canonical connection terminology and config schema (#3288))
  *   #3341 (Template DCI threshold changes are not synchronized to nodes)
  *   #3342 (Replace Google Breakpad with own crash-dump generation code on Windows)
  *   #3343 (Stable per-element GUID identity for dashboard elements)
  *   #3344 (AI assistant skill for building dashboards)
  *   #3345 (Add per-database (per-schema) statistics to MySQL subagent)
  *   #3346 (Web service request headers silently truncated at 2048 bytes)
  *   #3348 (add alarm category(as defined in EPP) to /v1/alarms new API call)
  *   #3349 (Inconsistent zoneUIN interpretation in address lists: IsAddressInTopologyExcludedSubnet treats zone 0 as "all zones")
  *   #3350 (Dashboard metric picker should handle {instance-value} macro)
  *   #3352 (Table Value Dashboard element should show only table DCIs in it's picker)
  *   #3353 (STP topology discovery creates false inter-switch links across Huawei M-LAG pair)

* Thu Jun 11 2026 Alex Kirhenshtein <alk@netxms.org> - 6.1.4-1
  * Improved data migration performance when upgrading from 5.x and earlier versions to 6.1
  * Fixed bug in stacked chart drawing (manifested as unresponsive client)
  * Fixed issues:
  *   #3284 (nxdbmgr: migration fails on empty items.transformed\_datatype with PostgreSQL)
  *   #3290 (Text in Status Explanation unreadable due to it's color)
  *   #3291 (Fixed time frame setting not preserved when chart view is pinned or moved between areas)
  *   #3298 (DCI image map element tooltip shows only DCI name, not current value)
  *   #3306 (Agent list instance discovery not working via gateway node on sensor)
  *   #3309 (Add /health endpoint in nxmc/web)

* Tue May 26 2026 Alex Kirhenshtein <alk@netxms.org> - 6.1.3-1
  * Improved AI assistant access to DCI thresholds
  * Improved AI assistant access to alarms
  * AI assistant can initiate polls
  * Improved Qtech driver
  * Improved Cisco SB driver
  * Added driver for Lenovo switches
  * Added driver for BDCOM switches
  * Added driver for Bulat switches
  * Added driver for Origo switches
  * Server no longer attempts to retry agent package deployment after non-transient errors
  * Configurable page size in log viewer
  * Fixed small issues in SNMP printer template
  * Fixed issues:
  *   #3202 (Problems with audit log filtering condition)
  *   #3205 (Cropped login form on first run of nxmc on RPi)
  *   #3230 (New and changed device drivers)
  *   #3232 (Disabled push DCI continues accepting newly pushed data)
  *   #3233 (Commands on Overview Windows are shown like gray rectangles)
  *   #3234 (.apkg package fails to install under dash due to bash-only [[ ]])
  *   #3235 (Display switch IP address in IP/MAC search results)
  *   #3236 (Server name is shown in black in GUI header)
  *   #3237 (Agent should verify installer signature when upgrading itself on Windows)
  *   #3238 (Server crash on shutdown due to use-after-free in the notification channel worker thread)
  *   #3239 (Filter values are not set when popping out log viewer)
  *   #3240 (Windows agent breaks Store app launches by loading UsrClass.dat of logged-on users)
  *   #3245 (AI assistant: add composite 'operational-status' triage tool)
  *   #3246 (Threshold line not shown on chart if threshold value is bigger then maxint)
  *   #3247 (Thresholds values should be inverted on chart if "invert values" is selected for a data source)
  *   #3248 (Filter in Status Map dashboard element is slow)
  *   #3250 (Agent tunnel bind fails with error 923 on OpenSSL 3.5.x)
  *   #3253 (Empty f-string in NXSL script result in data stack underflow)
  *   #3255 (Node without IP address and connected by agent tunnel only never marked as unreachable or down)
  *   #3260 (C:\ in file manager incorrectly expanded to C:\Windows\system32)
  *   #3267 (Script contents are deleted when dragging "Execute script" view from one docking area to another)
  *   #3270 ("Do not show this message again" in "This DCI was added by instance discovery" dialog is not persisted across console restarts)
  *   #3272 (No option to configure automatic column resize in DCI summary tables)
  *   #3275 (Package deployment jobs should be cancelled if corresponding package is deleted from server)
  *   #3276 (Send updates to Package deployment jobs view)
  *   #3279 (Cannot upload file to server from nxmc if web server is running on Windows)

* Tue May 26 2026 Alex Kirhenshtein <alk@netxms.org> - 6.1.3-1
  * Improved AI assistant access to DCI thresholds
  * Improved AI assistant access to alarms
  * AI assistant can initiate polls
  * Improved Qtech driver
  * Improved Cisco SB driver
  * Added driver for Lenovo switches
  * Added driver for BDCOM switches
  * Added driver for Bulat switches
  * Added driver for Origo switches
  * Server no longer attempts to retry agent package deployment after non-transient errors
  * Configurable page size in log viewer
  * Fixed small issues in SNMP printer template
  * Fixed issues:
  *   #3202 (Problems with audit log filtering condition)
  *   #3205 (Cropped login form on first run of nxmc on RPi)
  *   #3230 (New and changed device drivers)
  *   #3232 (Disabled push DCI continues accepting newly pushed data)
  *   #3233 (Commands on Overview Windows are shown like gray rectangles)
  *   #3234 (.apkg package fails to install under dash due to bash-only [[ ]])
  *   #3235 (Display switch IP address in IP/MAC search results)
  *   #3236 (Server name is shown in black in GUI header)
  *   #3237 (Agent should verify installer signature when upgrading itself on Windows)
  *   #3238 (Server crash on shutdown due to use-after-free in the notification channel worker thread)
  *   #3239 (Filter values are not set when popping out log viewer)
  *   #3240 (Windows agent breaks Store app launches by loading UsrClass.dat of logged-on users)
  *   #3245 (AI assistant: add composite 'operational-status' triage tool)
  *   #3246 (Threshold line not shown on chart if threshold value is bigger then maxint)
  *   #3247 (Thresholds values should be inverted on chart if "invert values" is selected for a data source)
  *   #3248 (Filter in Status Map dashboard element is slow)
  *   #3250 (Agent tunnel bind fails with error 923 on OpenSSL 3.5.x)
  *   #3253 (Empty f-string in NXSL script result in data stack underflow)
  *   #3255 (Node without IP address and connected by agent tunnel only never marked as unreachable or down)
  *   #3260 (C:\ in file manager incorrectly expanded to C:\Windows\system32)
  *   #3267 (Script contents are deleted when dragging "Execute script" view from one docking area to another)
  *   #3270 ("Do not show this message again" in "This DCI was added by instance discovery" dialog is not persisted across console restarts)
  *   #3272 (No option to configure automatic column resize in DCI summary tables)
  *   #3275 (Package deployment jobs should be cancelled if corresponding package is deleted from server)
  *   #3276 (Send updates to Package deployment jobs view)
  *   #3279 (Cannot upload file to server from nxmc if web server is running on Windows)

* Tue May 12 2026 Alex Kirhenshtein <alk@netxms.org> - 6.1.2-1
  * Script entry point can be specified in "execute NXSL script" actions
  * Improved performance of data migration when upgrading from versions before 6.0
  * File manager subagent supports `nofollow` (do not follow symlinks) option for configured roots
  * Notification channel drivers that accepts endpoint URLs in configuration or as recipient explicitly forbids any protocols besides http(s)
  * Fixed intermittent SNMP proxy failures
  * Fixed regression in SNMP walk that broke handling of buggy agents returning table rows in random order
  * Fixed pre-authentication buffer overflow in SNMPv3 USM parser
  * Fixed bug in updating instance discovery DCIs from templates
  * Fixed pre-authentication OOB read in NXCP binary message parser
  * Fixed the SHA-1 + AES-192/256 and SHA-224 + AES-256 key extension bug in SNMP library
  * Fixed default object tool Connect SSH
  * Fixed issues with language switch in nxmc
  * Updated Brazilian Portuguese translation
  * Added cisco performance monitoring template
  * Fixed issues:
  *   #2290 / NX-2081 (Allow to go to object details from event log source with right click option)
  *   #3195 (Slow query from idata tables on MySQL)
  *   #3199 (Add agent metric to read smartctl raw values)
  *   #3200 (Port in Ports view should be selected when right-clicking it)
  *   #3208 (Add Nodes via ARP Cache Tab)
  *   #3211 (Set browser document title for RWT shells)
  *   #3212 (filemgr subagent: path-traversal weaknesses in CheckFullPath / GetRealPath)
  *   #3219 (Legacy web API: java.lang.NoClassDefFoundError: jakarta/servlet/ServletContext)
  *   #3222 (Dragging of tabs to currenly hidden docking area)
  *   #3223 (Allow dragging tabs from main area to docking areas)

* Thu Apr 16 2026 Alex Kirhenshtein <alk@netxms.org> - 6.1.1-1
  * Notification channel driver for Matrix
  * Improved status poll implementation when poll count for status change is greater than 1
  * Fixed bug in context menu display in alarm view, data collection view, and other table views
  * Fixed background colors in alarm view
  * Fixed issues:
  *   #2471 / NX-2264 (In rack view, tooltip is shown for chassis, not for its elements)
  *   #2560 / NX-2354 (Agent file policy are not propagated to cluster member nodes)
  *   #2978 / NX-2776 (Add additional parameters to events created from synchronized Windows Events)
  *   #3018 / NX-2816 (L2 topology map is built with same interface used multiple times)
  *   #3036 / NX-2834 (Do not display value in percent in bar chart legend)
  *   #3126 / NX-2926 (Logwatch last read location is incorrectly saved for Windows agent)
  *   #3166 (Escape special characters in Prometheus metric argument values)
  *   #3173 (Set restrictive file permissions on auto-generated cert/key files)
  *   #3175 (CTabFolder high CPU consumption in Infrastructure and Entire Network)
  *   #3176 (Support for installed product list retrieval on apk-based distributions)
  *   #3189 (Incorrect current value in chart legend)
  *   #3190 (Multiple Asterisk subagent metrics fail on newer Asterisk versions)

* Sat Apr 11 2026 Alex Kirhenshtein <alk@netxms.org> - 6.1.0-2
  * libethernetip moved to netxsm-base (now used by both server and agent)

* Thu Apr 09 2026 Alex Kirhenshtein <alk@netxms.org> - 6.1.0-1
  * Metric data ingestion from OTLP (Open Telemetry Protocol)
  * Integration with Oxidized (network device backup system)
  * Connection tracking for nodes / MAC addresses
  * Two-factor authentication can be enforced on group level or globally
  * View rearrange in pin areas and move between pin areas using drag and drop
  * New event templates can be created directly from event selector
  * Removed hard limit of 16 items on charts
  * Use ipNetToPhysicalTable in addition to ipNetToMediaTable for reading ARP cache via SNMP
  * Implemented metric Net.IP.Stats.TCPConnections with named parameters for counting TCP connections with optional state and IP version filtering
  * Added agent list System.CPU.Instances for CPU instance discovery on all platforms
  * Service accounts (can login only via web API using tokens)
  * Added option to move and reorder columns in table and tree view
  * Fixed editing of mapping table name, description and flag
  * Implemented metric System.IO.DiskTime for AIX, FreeBSD, Mac OS X, and Solaris
  * Port forwarding in object tools allows conection to remote address from tool target node
  * Improved trusted device implementation for 2FA
  * Improved NXSL editor in web UI
  * Session agent for Linux with screenshot functionality
  * Added Find to MIB Explorer with support for searching by OID, name, and description
  * Full process metrics suite for Darwin subagent implemented
  * Improved alarm loading performance on server startup
  * AI skills and functions can be selectively disabled by system administrator
  * Improved AI assistant data security
  * Added driver for Zyxel ES switch line
  * Network discovery filter script provides access to agent metrics on discovered node
  * Mutually exclusive templates
  * Throttling for notification channels
  * Security contexts in NXSL
  * Separate set of SNMP credentials for polling and trap receiving
  * Correct parsing of syslog messages according to RFC5424
  * Option to exclude certain subnets from topology, allowing duplicate IP addresses
  * Deploy new / upgrade existing report definitions from GUI
  * Alarm notification popups in web UI
  * Metrics for certificates in Windows certificate store
  * Support for SSH keyboard-interactive authentication method
  * New NetXMS installations generate self-signed certificate for agent to server connection
  * EtherNet/IP proxy support in agent and server
  * Absence detection mode in log parser rules
  * Server configuration option to limit minimal SNMP version
  * Tool for explaining object status calculation
  * Display Wi-Fi clients on L2 map
  * Fixed issues:
  *   #4 (DCI Table for SNMP values doesn't show any values)
  *   #253 (NXSL select min/max picks wrong when-clause when winner is not in last position)
  *   #375 / NX-169 (Use layer 2 topology information for event correlation)
  *   #644 (Fixed race condition in table threshold conditions editor)
  *   #673 / NX-462 (Display L2 routes - "MAC route to" and "MAC route from")
  *   #804 / NX-593 (Connection history for nodes, IP and MAC addresses)
  *   #864 / NX-653 (Parameter Oracle.TableSpace.Status returns data collection error for offline tablespace)
  *   #996 / NX-786 (Maintenance mode context menu should be aware of the current state of the node)
  *   #1155 / NX-945 (Screenshot support on Linux)
  *   #1227 / NX-1017 (There should be generated event and created alarm in case of problems with Action execution)
  *   #1342 / NX-1132 (MAC addresses in tables)
  *   #1438 / NX-1228 (SNMP down not correlated to Proxying Agent down)
  *   #1532 / NX-1322 (Object Tools - Edit Input Fields - Can't edit name after saving)
  *   #1533 / NX-1323 (Object Tools - Input Fields - Improvements)
  *   #1544 / NX-1334 (nxdbmgr import fails on oracle)
  *   #1562 / NX-1352 (Add filtering for performance tab)
  *   #1600 / NX-1390 (nxdbmgr - new "object consistency reset" function)
  *   #1705 / NX-1495 (Support for array properties in WMI.Query)
  *   #1789 / NX-1579 (Improve L2 topology based event correlation)
  *   #1794 / NX-1584 (Console doesn't tell user that ICMP subagent is missing)
  *   #1801 / NX-1591 (Wrong IP address discovery on Cisco ASA in failover configuration)
  *   #1850 / NX-1640 (Alarm list not refreshed when backend DB connection lost)
  *   #1895 / NX-1685 (Option to return threshold value and actual value from threshold script)
  *   #1972 / NX-1762 (Ensure, that agent is checking on startup, that all policy files have corresponding entries in agent DB)
  *   #2084 / NX-1874 (Replace special DCI macros with standard EPP macros)
  *   #2098 / NX-1889 (Add additional checks on deduplication by reading more data via SNMP)
  *   #2118 / NX-1909 (Ethernet-IP interface only checks one interface)
  *   #2159 / NX-1950 (When importing EPP configuration with actions not present in system console should give a warning)
  *   #2180 / NX-1971 (Populate object tools input fields with predefined values)
  *   #2206 / NX-1997 (Windows event log synchronization should synchronize records that were created while agent was not running)
  *   #2248 / NX-2039 (Add Date&Time Picker input field type)
  *   #2325 / NX-2117 (Chassis modules position calculated incorrectly in rack)
  *   #2331 / NX-2123 (Table Last Value view is not refreshed correctly)
  *   #2343 / NX-2135 ("nxdbmgr init" should generate random password for "admin" user and show it to admin during installation)
  *   #2349 / NX-2141 (Replace empty primary hostname with 0.0.0.0)
  *   #2354 / NX-2146 (Fix /lib/systemd/system/nxagentd.service PIDFile)
  *   #2359 / NX-2151 (Implement alarm notification popups in web UI)
  *   #2364 / NX-2156 (User filter for Process.Count parameter on Darwin)
  *   #2475 / NX-2268 (nx-collect-server-diag shoul be fixed to ask for credentials for nxadm)
  *   #2492 / NX-2285 (Selection dialog for instance discovery data source)
  *   #2599 / NX-2393 (Create new NXSL function instead of format())
  *   #2608 / NX-2402 (Add ability to fill vendor, product name, product version and serial number from conf poll hook script)
  *   #2615 / NX-2409 (Issues when renaming event used in log parser policy)
  *   #2622 / NX-2416 (SYS\_DUPLICATE\_IP\_ADDRESS on service interfaces of Juniper routers)
  *   #2635 / NX-2429 (Add option to create SNMP table from MIB Explorer)
  *   #2639 / NX-2433 (Dashboard widget "Gauge" should display error if a DCI is in error state)
  *   #2660 / NX-2454 (Unexpected SYS\_DUPLICATE\_IP\_ADDRESS generation)
  *   #2662 / NX-2456 (Have separate set of SNMP credentials for polling and trap receiving in node properties)
  *   #2689 / NX-2483 (Dashboard Status Indicator with DCI Template source picks only one DCI)
  *   #2735 / NX-2530 (Add system events SYS\_NODE\_DELETED and SYS\_OBJECT\_DELETED)
  *   #2748 / NX-2543 (Active discovery for zones without zone proxy fails silently)
  *   #2758 / NX-2555 (Add ability to make two or more templates mutually exclusive)
  *   #2768 / NX-2565 (Link on map is not removed when same switch port connected to another interface of same PC)
  *   #2786 / NX-2583 (Do not show clusters in subnet tree if they do not have subnet as a parent)
  *   #2792 / NX-2589 (Add CPU usage in % in processes tab)
  *   #2794 / NX-2591 (Importing dashboard without matching node and dci imports it as context dashboard)
  *   #2825 / NX-2622 (Remove Utilization information on node's interfaces when corresponding DCIs are deleted or go into Error)
  *   #2826 / NX-2623 (Agent do not collect windows event log records in custom journal)
  *   #2837 / NX-2634 (Deploy new / upgrade existing report definitions from GUI)
  *   #2890 / NX-2687 (Add metrics for certificates in Windows certificate store)
  *   #2895 / NX-2692 (Terminate unexpected up alarms when interface is disabled)
  *   #2861 / NX-2658 (delete nodes process cause high cpu)
  *   #2903 / NX-2700 (Add server configuration to limit minimal SNMP version)
  *   #2909 / NX-2706 (Add the ability to syslog parser - "execute processing only if there was no event or entries in the syslog parser")
  *   #2922 / NX-2719 (SQL query failed invalid byte sequence for encoding)
  *   #2927 / NX-2724 (Display Wi-Fi clients on L2 map)
  *   #2934 / NX-2731 (Have stage1 and stage2 filter scripts inside Network Discovery view)
  *   #2948 / NX-2745 (Add Expand All / Collapse All buttons to Software Packages search view)
  *   #2951 / NX-2748 (Do not fallback to management node if unable to find node for macro expansion)
  *   #2961 / NX-2759 (Show External Resources in Additional Object Information)
  *   #2963 / NX-2761 (Default map setting for link color)
  *   #2982 / NX-2780 (Events and Push DCI's from logwatch policies should be sent only to the source server of policy)
  *   #2987 / NX-2785 (Throttling for notification channels)
  *   #3000 / NX-2798 (Labels on the charts (and tooltips) always show in K/M, even when legend show values in KiB/MiB)
  *   #3030 / NX-2828 (Display the last change date in agent policy list)
  *   #3045 / NX-2843 (Allow to change helpdesk reference on alarm from script)
  *   #3048 / NX-2846 (Store last position for Windows Event Sync (wineventsync) subagent)
  *   #3049 / NX-2847 (Limit for how many days missed windows events should be processed)
  *   #3064 / NX-2862 (.zip package deployment issues)
  *   #3070 / NX-2868 (Add output console in Object Query)
  *   #3080 / NX-2878 (Add EPP rule GUID and name to Action Log and EPP rule name to Notification Log)
  *   #3087 / NX-2886 (.apkg package should abort on systems where agent is installed from packages)
  *   #3089 / NX-2888 (Add notification on the object view: "agent restart pending" with button "restart")
  *   #3102 / NX-2901 (No error displayed when read-only user edits a DCI)
  *   #3136 (Skip repeated values in "Show history" on the DCI)
  *   #3137 (Agent reports less installed software packages when user is not logged in)
  *   #3140 (Tab key moves cursor to the right)
  *   #3144 ("Go to Template DCI" does not work for instance discovery)
  *   #3147 (Thresholds with repeat event option set keep generating events even when threshold processing on DCI is disabled)
  *   #3149 (Add support for SSH keyboard-interactive authentication method)
  *   #3151 (New NetXMS installations should generate self signed certificate for Agent to server connection)
  *   #3154 (Enable SSL certificate verification for AI provider connections)
  *   #3155 (Add SYSTEM\_ACCESS\_USE\_AI\_ASSISTANT access right)
  *   #3156 (Add missing audit logging for trap mapping operations)
  *   #3157 (Add EtherNet/IP proxy support to agent and server)
  *   #3159 (linux/netlink.h not detected on Alpine)
  *   #3160 (Asterisk subagent: remove exosip dependency)
  *   #3161 (Topology poll on switch connected to Juniper switch incorrectly identifies connected ports)
  *   #3164 (Virtual IP cluster resource is moved with delay, if node where it was is suddenly disconnected)
  *   #3174 (Object tool filter should support isSSH)
  *   NX-175 (Hide/Show some colums in tables)
  *   NX-575 (Add object menu and 'Go to object' to subnet "Address Map")
  *   NX-1008 (Add option to have "sample" count that is required before deactivation event generation)
  *   NX-1925 (Add ability to export/import mapping tables)
  *   NX-1961 (Tool for explaining object status calculation)
  *   NX-2585 (Implement correct parsing of syslog messages according to RFC5424)
  *   NX-2615 (Add ability to exclude certain subnets from topology, allowing to have duplicate IP addresses)
  *   NX-2749 (Fallback proxy for Telegram notification channel)
  *   NX-2805 (Terminate long-running NXSL scripts on server shutdown)
  *   NX-2820 (Metadata for columns of tables from dbquery subagent)
  *   NX-2852 (Option to regenerate threshold event if DCI value changed)
  *   NX-2864 (Scripts referenced by another scripts are not added automatically to the export)
  *   NX-2874 (Implement security contexts in NXSL)
  *   NX-2890 (Perspective switched should support two modes - normal and narrow)
  *   NX-2921 (New feature in file delivery policy: delete file)
  *   NX-2930 (Forbid creation of table columns with identical names)
  *   NX-2931 (Display enums and display hint in MIB explorer)
  *   NX-2934 (System.IO.DiskTime global total sums percentages across disks, producing unusable values)

* Mon Mar 16 2026 Alex Kirhenshtein <alk@netxms.org> - 6.0.5-1
  * Fixed error in log view after console reconnect
  * Fixed incorrect gap detection on line charts
  * Fixed bug in handling permanent authentication token expiration time
  * Fixed server crash during dashboard template processing
  * Added -Z/-L mappings for AI, deployment, downtime, and incident log tables in nxdbmgr
  * Fixed issues:
  *   #1052 / NX-842 (Ability to switch bar chart from lef-to-right rendering to right-to-left)
  *   #2561 / NX-2355 (An IP address from a Cluster object does not appear on a map in the address map)
  *   #3033 / NX-2831 (Custom attribute value lost on child object)
  *   #3050 / NX-2848 (Issues pinning views on WEB UI)
  *   #3139 (serial\_number field on nodes table too small)

* Wed Mar 04 2026 Alex Kirhenshtein <alk@netxms.org> - 6.0.4-1
  * File delivery policy deployment uses separate agent connection to avoid interference with data collection
  * NXSL removes trailing zeroes from floating point value representation (unless explicitly set as string)
  * Database manager supports parallel table migration
  * Internal node name resolver cache in syslog processor
  * Fixed issues:
  *   #2378 / NX-2171 (In Configuration-\>Object Tools-\>General-\>Icon, give more info about image size accepted)
  *   #2920 / NX-2717 (Custom attribute conflict is not resolved back to normal)
  *   #3128 / NX-2928 (Add --resolve parameter option to NetworkService.Status)
  *   #3129 / NX-2929 (Left column of elements not displayed in interface Overview tab)
  *   NX-2932 (File deployment from multiple policies should be serialized)
  *   NX-2933 (External metric provider may leave orphaned processes on Windows)

* Tue Feb 24 2026 Alex Kirhenshtein <alk@netxms.org> - 6.0.3-1
  * Added wireless controller bridge for Aruba Instant controllers (PR #257)
  * Improved interactive SSH mode support
  * Improved web API
  * Windows agent renames in-use files during upload if they cannot be replaced
  * Fixed incorrect handling of empty tool call list in LLM response
  * Fixed bug in database schema upgrade on Microsoft SQL Server
  * Fixed issues:
  *   NX-2369 (Option to add number of items in a container)
  *   NX-2867 (Disable "Create database and database user before initialization" if SQLite selected in Windows installer)
  *   NX-2922 (New agent actions: enable / disable ExternalMetricProvider)

* Fri Feb 13 2026 Alex Kirhenshtein <alk@netxms.org> - 6.0.2-1
  * Added wireless controller bridge for UniFi controllers (PR #255)
  * Small fixes in background conversion of collected data
  * Improved AI assistant guardrails
  * Added internal metrics for monitoring AI providers usage
  * Added TLS support in web API using monitored reproxy process
  * Fixed issues:
  *   NX-1658 (Drag and Drop confirmation prompt)
  *   NX-2495 (Do not treat disk I/O error as file rotation in log file monitoring)
  *   NX-2900 (Business Service check script editor should have hint)
  *   NX-2907 (ssh.nsm can not be loaded on Windows)
  *   NX-2913 (Cluster DCI is not populated to nodes under cluster)
  *   NX-2919 (Push DCI from agent log parsing may come in wrong order)
  *   NX-2925 (Proxy selector should show only relevant objects)

* Mon Feb 09 2026 Alex Kirhenshtein <alk@netxms.org> - 6.0.1-1
  * Improved database upgrade procedure (no long data conversion during upgrade)
  * Agent environment can be set from server using custom attributes
  * Fixed object names not resolved on "Dashboards and Maps" property page (showing object IDs instead of names)
  * Fixed missing action list loading in Event Processing Policy editor
  * Fixed business service uptime calculation for business services containing other business services
  * Fixed database upgrade procedure failure on Microsoft SQL Server
  * Added support for Anthropic API for AI agent
  * Implemented changes proposed in PR #155 (IP address wipe on DNS resolution failure and DNS resolution conflict detection)
  * Fixed NumberFormatException in legacy REST API when setting object flags with high bit (values >= 0x80000000)

* Tue Feb 03 2026 Alex Kirhenshtein <alk@netxms.org> - 6.0.0-1
  * Integrated AI assistant and AI agent
  * AI-powered anomaly detection
  * Built-in basic incident management
  * Improved SSH support
  * Event processing rules with empty filters are skipped (instead of "match all" behavior)
  * Instance discovery for push DCIs
  * Any NXSL object can be converted to JSON
  * Optional function calls in NXSL
  * New NXSL operator "has" for simplified bit field tests
  * Changed NXSL variable lookup priority (local variables now have higher priority)
  * New NXSL keyword "local" for explicit creation of local variable
  * NXSL functions and string methods for fuzzy matching
  * New methods in NXSL classes JsonObject and JsonArray to set value with explicit data type
  * Improved web service call interface in NXSL
  * Removed unused 'Objects.Security.ReadAccessViaMap' server configuration variable
  * Node decommissioning
  * Fixed unique constraint failure for network\_map\_deleted\_nodes table
  * Added SNMP Walk button to MIB Explorer with the option to walk OIDs not present in NetXMS MIB database
  * Integration with HashiCorp Vault for secure credential management
  * Server database password can be provided via external command
  * Added lock for database inline upgrade
  * DCI option to interpret unsupported state as data collection error
  * New internal table Server.Queues
  * Objects can be marked as "hidden"
  * Drill-down option for dashboard element "Status indicator"
  * Drivers for Planet LAN switches
  * Drivers for Planet industrial switches
  * Fixed "Go to DCI" action
  * Dropped support of AIX 6.1
  * Reworked configuration export/import to use JSON instead of XML; XML import is retained for backward compatibility
  * Fixed deadlock in session termination caused by DCI force poll reference leak
  * Fixed interface IP address access by adding lock to prevent use-after-free
  * Fixed issues:
  *   NX-119 (Add support for drops counters on interfaces)
  *   NX-352 (Use display hint from MIB files in server and command line tools)
  *   NX-484 (Open Event Log from Event monitor)
  *   NX-507 (Show effective ACL for object)
  *   NX-531 (Use ENTITY MIB for physical port mapping)
  *   NX-600 (MikroTik authentication failure alarms from syslog)
  *   NX-616 (nxdbmgr should detect missing proxy node for item)
  *   NX-660 (Scroll network map by dragging on empty space)
  *   NX-753 (Interface speed mismatch or under-utilization detection)
  *   NX-879 (Agent explorer (like MIB explorer))
  *   NX-983 (Event details accessible from event monitor)
  *   NX-1072 (SNMP context support in data collection)
  *   NX-1293 (Insert data with timestamp from NXSL)
  *   NX-1439 (Dashboard widget "Table" should notify user DCI is in error state instead of showing empty table)
  *   NX-1443 (Merge threshold/table threshold rules in default EPP)
  *   NX-1795 (On TimescaleDB when DCI storage class changes historical data should get copied to new storage class)
  *   NX-1826 (Graph option to not join lines if time between is over a specific value)
  *   NX-1872 (DCI Table column ordering)
  *   NX-1917 (Add "Copy SQL" button to Log viewers)
  *   NX-1979 (Ability to set DCI into maintenance mode)
  *   NX-2160 (Option to not show default columns in Find Object -> Query results)
  *   NX-2188 (Add search/filter in network maps)
  *   NX-2202 (Add access to alarm's related event list from NXSL)
  *   NX-2246 (Add report retention and housekeeper in reporting server)
  *   NX-2344 (Decommissioning for nodes)
  *   NX-2398 (Add method for node and interface setPollCountForStatusChange)
  *   NX-2437 (Ability to change MAC address on an interface)
  *   NX-2447 (Add ability to instance-discover notification channels and server queues)
  *   NX-2462 (Add "value with multipliers and units" column in DCI history view)
  *   NX-2496 (Add methods to Tunnel class for binding new tunnels)
  *   NX-2497 (Add option "go to DCI" for alarms that are related to a DCI)
  *   NX-2558 (Add separate access right to manage agent policies within templates)
  *   NX-2573 (Event template editor window is not resizable)
  *   NX-2579 (User is not able to create node without having access on whole zone if zonning is enabled)
  *   NX-2588 (Show unsupported DCIs by default)
  *   NX-2612 (EPP rule import does not warn that a rule is referring missing event)
  *   NX-2638 (After disabling a DCI in template there's no message with apply button is displayed)
  *   NX-2643 (Add function to read list of available packages (and versions) in package manager from NXSL)
  *   NX-2655 (Add an option to select sort column and ASC\DES for Table DCI on Dashboard)
  *   NX-2677 (Remove support of \ in macro processing)
  *   NX-2697 (Improve management of authentication tokens)
  *   NX-2709 (Automatically add scripts mentioned in macros in configuration export view)
  *   NX-2710 (Traffic graphs for interface on overview)
  *   NX-2722 (Add attributes of class User to Alarm and AlarmComment class)
  *   NX-2736 (NXSL function to return DCI values as (timestamp, value) tuples)
  *   NX-2743 (Do not execute EPP rule if it has no filters)
  *   NX-2747 (Add threshold id to event parameters)
  *   NX-2756 (Events are not correlated across server restarts)
  *   NX-2757 (Add view deactivation on perspective change)
  *   NX-2758 (NXSL function to find all DCIs of a node that have specific related object)
  *   NX-2763 (Dashboard charts ignore multiplier setting in DCI)
  *   NX-2771 (Display current grace period for automatic template removal in template property page)
  *   NX-2773 (Rework threshold event repetition to exact interval)
  *   NX-2774 (Allow to specify column for instance-name for instance discovery from a table)
  *   NX-2778 (Logwatch should save file position in agent DB)
  *   NX-2779 (Add instance value as event parameter)
  *   NX-2789 (Add separate boolean attributes to represent state bits in NXSL network object classes)
  *   NX-2791 (Keep timestamp of when interface peer information was last updated)
  *   NX-2792 (New way to create links on custom map that would set link interfaces from topology)
  *   NX-2803 (Repeat interface and network service events when node goes out of maintenance)
  *   NX-2810 (Log parser metrics work correctly if only one file is given to the parser)
  *   NX-2811 (Data collection edit mode displayed incorrectly when going from a template to a node)
  *   NX-2814 (Auto link objects should allow object linking even if non object elements are selected)
  *   NX-2815 (Leave disabled "Link objects" option in menu when multiple objects are selected)
  *   NX-2817 (Rename MapLinkStyle:: constants)
  *   NX-2818 (Investigate and update MySQL monitoring subagent)
  *   NX-2823 (Drill-down dashboard not opening)
  *   NX-2824 (Use float for delta per second or minute calculation)
  *   NX-2826 (Automatic dashboard creation from template)
  *   NX-2830 (Add option to export-import syslog and windows event processing rules)
  *   NX-2839 (DCI "Query" button fails silently on error)
  *   NX-2840 (Add parameterized metrics for structured metric provider)
  *   NX-2841 (Add ability to monitor and control systemd services on Linux)
  *   NX-2842 (Pinned line chart changes time period also for original chart)
  *   NX-2844 (Header with DCI name, [DCI metric] and units in DCI history view)
  *   NX-2854 (Ability to specify default column type for agent external table)
  *   NX-2857 (Limit notification channel message queue and create event when limit is hit)
  *   NX-2858 (Add debug console command to clear notification channel queue)
  *   NX-2863 (Stop list for ports)
  *   NX-2869 (Local variable should have priority over object attributes in object query)
  *   NX-2870 (NXSL keyword to explicitly declare variable as local)
  *   NX-2871 (Add SYS\_IF\_UNMANAGED event)
  *   NX-2873 (Rename "Full configuration poll")
  *   NX-2877 (Show "What's new" only to specific users and only once)
  *   NX-2879 (Add GUID support in EPP editor filter)
  *   Nx-2882 (Ask whether to delete or detach DCIs on template deletion)
  *   NX-2884 (Use character limit for varchar fields on Oracle)
  *   NX-2887 (Use DCI multiplier configuration to format DCI value in DCI summary tables in Grafana Infinity API)
  *   NX-2889 (New DCI option: save only every n-th sample)
  *   NX-2891 (Add lastAlarmId attribute to Event class)
  *   NX-2892 (callWebService() does not set errorMessage if EnableWebServiceProxy is not enabled)
  *   NX-2894 (DCI description not appearing in Data Source table in Saved Graph)
  *   NX-2895 (Action with event and without alarm using DCI macro crashes server)
  *   NX-2896 (Unified DCI template matching for context dashboard elements)
  *   NX-2902 (In the notification channel, when using telegram and Proxy and DisableIPv6 = true, the server queries DNS IPv6 AAAA)
  *   NX-2903 (Add support for # character in cron format)
  *   NX-2904 (System.IO.DiskTime calculated incorrectly on Windows)
  *   NX-2905 (Report Windows Store Installed Applications in Software Inventory)
  *   NX-2906 (Values sent by nxapush should be cached in agent DB if connection to server is not available)
  *   NX-2908 (Object/Tag should be displayed as <context> for DCI template elements of dashboard status indicator)
  *   NX-2912 (Last known table value is shown instead of error when table DCI is in error due to connectivity loss to agent)
  *   NX-2914 (DCIs from cluster are not reapplied to nodes under cluster on housekeeper run)
  *   NX-2915 (DCIs with template <unknown> left on nodes when a cluster is deleted)

* Thu Dec 04 2025 Alex Kirhenshtein <alk@netxms.org> - 5.2.8-1
  * Structure of idata and tdata tables on PostgreSQL reverted to previous schema
  * nxadm command line option to check if server process is running and has completed initialization
  * Fixed bug in reading physical disk information on Windows
  * Fixed command injection vulnerability in PhysicalDisk.* metrics
  * Fixed issues:
  *   NX-2656 (Improve UX of the notification popup - X should close message, not the whole dialog)
  *   NX-2801 (New version of JQ library on Windows)
  *   NX-2827 (Allow editing of tools added to Object Tools dashboard element)
  *   NX-2872 (%d format string incorrectly handled in chart legend)
  *   NX-2875 (PhysicalDisk.SmartAttr() metric not working)
  *   NX-2876 (Incorrect value for System.CPU.Count on Windows machines with more than 64 logical processors)

* Thu Nov 06 2025 Alex Kirhenshtein <alk@netxms.org> - 5.2.7-1
  * Subagent for monitoring Redis database
  * Optimizations in server process memory usage
  * Fixed bug that cause completed system scheduled tasks not being deleted from database
  * Fixed incorrect behavior of NXSL functions Math::Min and Math::Max when first argument is an array
  * Fixed server crash on zero period query for business service uptime
  * Fixed incorrect VLAN list retrieval on some Juniper switches
  * Fixed issues:
  *   NX-2594 (Possible server deadlock in network discovery)
  *   NX-2652 (Improve overview page for interfaces)
  *   NX-2813 (duplicate key value violates unique constraint "interface\_vlan\_list\_pkey")
  *   NX-2836 (Unbind not working from Agent Tunnels view)
  *   NX-2837 (Cannot read threshold summary: incompatible operation in Thresholds view on rack)
  *   NX-2850 (Tab keyboard button not working in script editor in WEB UI)
  *   NX-2853 (Add option to merge separators for agent external table)
  *   NX-2856 (Business service availability report crash server process)
  *   NX-2859 (Add internal table with notification channels)

* Wed Sep 17 2025 Alex Kirhenshtein <alk@netxms.org> - 5.2.6-1
  * Added database manager lock to prevent starting background upgrade when it is already running
  * Post-upgrade welcome page can be disabled in client preferences
  * Fixed bug in handling of duplicate samples sent by agent in cache mode
  * Fixed bug in upgrading PostgreSQL database with duplicate data records
  * Fixed issues:
  *   NX-2832 (Filter not working in Business Service Checks view)
  *   NX-2833 (Line chart stacking does not work for data sources with Invert values on)
  *   NX-2835 (Add option to disable welcome screen message)

* Mon Sep 01 2025 Alex Kirhenshtein <alk@netxms.org> - 5.2.5-1
  * Agent configuration file options can be passed from command line
  * New AIX agent metrics: System.Memory.Physical.Client, System.Memory.Physical.ClientPerc, System.Memory.Physical.Computational, System.Memory.Physical.ComputationalPerc
  * User ACL reports generated in XLSX format
  * Improved driver for Ubiquity AirMax devices
  * Running configuration logged after log rotation
  * Configurable maximum size for cached routing tables
  * New metric USB.ConnectedCount in WinNT subagent
  * Fixed incorrect object status calculation after restarting server with resolved alarms
  * Fixed bug in network map display in dashboard widget
  * Fixed bug in calculation of physical CPU usage on AIX
  * Fixed missing agent database table file\_integrity
  * Fixed issues:
  *   NX-2794 (Add more info to log message: Potential node x.x.x.x in zone x rejected (IP address is known as cluster resource address))
  *   NX-2819 (DCI data recalculation not working for TimescaleDB)
  *   NX-2822 (Alarms not appearing if nxmc has reconnected)
  *   NX-2825 (Tables missing PK, this breaks master-master replication (at least in Postgres))

* Thu Jul 10 2025 Alex Kirhenshtein <alk@netxms.org> - 5.2.4-1
  * System event is generated when responsible user for object added or removed
  * Support for custom OUI database entries
  * Fixed bug in loading NXSL "stdlib" script
  * Add BOM sequence skip for structured data extractors (including web service extractor)
  * Network map fixes: refresh while drag, jumping labels on links and not saved object location after 'align to grid' action
  * NXSL function JsonParse sets global variables $jsonErrorMessage, $jsonErrorLine, and $jsonErrorColumn after parsing error
  * NXSL function JsonParse accepts optional second argument to control interpretation of integers as floating point numbers
  * Configurable data collection scheduling mode that requires connectivity before scheduling DCI for collection
  * Fixed issues:
  *   NX-2737 (Switch from obsolete SQLite shared cache mode to WAL mode)
  *   NX-2783 (Network discovery view shows "Invalid thread access" error on web)
  *   NX-2788 (Changing Objects.Nodes.SyncNamesWithDNS requires server restart, while it should not)
  *   NX-2790 (Interface Overview view should have node name when interface is under a circuit)
  *   NX-2795 (Selection on map is frequently lost)
  *   NX-2797 (Hide passwords in server configuration variables view)
  *   NX-2802 (Show units for server configuration variables)
  *   NX-2806 (Data collection scheduling mode that requires connectivity before scheduling DCI for collection)
  *   NX-2807 (EPP export does not escape < and > in XML attributes)

* Thu Jun 05 2025 Alex Kirhenshtein <alk@netxms.org> - 5.2.3-1
- Default timeout for service checks via netsvc subagent set to 1 second
- Fixed alarm severity text for Grafana API
- Forced plain text web service requests are cached separately
- Fixed issues:
-   NX-2766 (Template macros are not expanded in instance data filed in DCIs Instance discovery)
-   NX-2768 (Changes to VNC properties not logged to audit log)
-   NX-2770 (Object query result view pinning does not work)
-   NX-2777 (No favicon in new Web UI)
-   NX-2781 (Send all parameters of default email notification channel to reporting server)
-   #140 (SQL errors after converting database to TimescaleDB)

* Mon May 19 2025 Alex Kirhenshtein <alk@netxms.org> - 5.2.2-1
- Fixed insert into table "notification_log" for TimescaleDB
- Improved client performance, by disabling alarm refresh if tab is not active
- Fixed missing DCI on network map links when new DCI's are added on alreay opened map
- Added job progress indication within views
- Fixed issues:
-   NX-2733 (Do not show zone column in discovery targets if zoning is off)
-   NX-2742 (Add NXSL node object method for enabling/disabling SM-CLP polling)
-   NX-2751 (Delete scheduled tasks on node deletion)
-   NX-2752 (Add ICMP response time jitter internal DCI for ICMP response statistic collection)
-   NX-2754 (Separate error code for situation when TCP proxy is not enabled in agent config)
-   NX-2755 (NXSL Interface utilization values returned as int, without decimal point)
-   NX-2764 (Add PostgreSQL 17 support in monitoring subagent (pgi_stat_checkpointer))
-   NX-2765 (Increase command length in package manager)

* Tue Apr 08 2025 Alex Kirhenshtein <alk@netxms.org> - 5.2.1-1
- NXSL function PostEvent accepts any event source object
- Added option to set in maintenance all objects under Wireless Domain
- InfluxDB and Clickhouse drivers can be configured to use custom attributes of DCI's template
- Fixed bug in driver for Cambium CnPilot devices
- Fixed database connection leak during package deployment
- Fixed issues:
-   NX-2600 (Threshold for missing table instances never deactivated)
-   NX-2723 (Add Web API endpoint for object maintenance)
-   NX-2729 (Display hints for hook scripts in script library)
-   NX-2734 (When exporting event processing policy rule, automatically add referenced actions)
-   NX-2735 (Cannot delete user from object access control list)
-   NX-2740 (Modbus DCI becomes unsupported when proxy is unreachable)

* Thu Mar 27 2025 Alex Kirhenshtein <alk@netxms.org> - 5.2.0-1
- User-defined tags on data collection items
- Network maps can be shown in object's context in a same way as dashboards
- Improved package deployment
- NXSL math functions Min, Max, Average, MeanAbsoluteDeviation, and StandardDeviation accepts variadic arguments
- New NXSL function Math::Sum
- New NXSL array method indexOf
- Simplified loops over numeric ranges in NXSL using class "Range"
- Unicode escape sequences in NXSL string literals
- Script entry point can be given for script DCI
- Dot can be used as script entry point separator instead of slash
- Fan-out diver for ClickHouse
- Fixed direction and arrow size for Network Map links
- Reworked Network Map link label location calculation for multi link connection
- Configurable values for RADIUS authentication request attributes Service-Type and NAS-Identifier
- SM-CLP protocol support reworked and switched to SSH as a transport
- Fixed incorrect data and occasional server crashes in network discovery filter script
- Fixed issues:
-   NX-74 (New node options - "expected capabilities")
-   NX-1301 (Automatic traffic DCI linking to interface)
-   NX-2654 (Add agent running config object tool via db migration script)
-   NX-1302 ("Traffic" overlay for maps)
-   NX-2568 (Add case-insensitive versions of threshold operations "like" and "not like")
-   NX-2624 (Review SMCLP data source and switch it to SSH)
-   NX-2662 (Show map in tab on object)
-   NX-2667 (Context dashboard should be able to pick DCIs from child objects by specific DCI tag)
-   NX-2668 (Change all server configuration variables related to polling intervals to be modifiable without server restart)
-   NX-2680 (Add NXSL function Math::Sum)
-   NX-2681 (Add array method "indexOf")
-   NX-2686 (Put DCI to ERROR state if it's transformation script has compilation error)
-   NX-2689 (Add event ID (if available) to notification log)
-   NX-2694 (Add "front side only" property to rack objects)
-   NX-2695 (Fit rack image into the view both vertically and horizontally)
-   NX-2703 (Support Unicode escape sequences in NXSL string literals)
-   NX-2707 (Add method "createSensor" to container object classes in NXSL)
-   NX-2716 (Agent metric that reports server's access level to that agent)
-   NX-2721 (Add $ipAddress variable of class InetAddress in Hook::AcceptNewNode script)
-   NX-2725 (NetXMS does not fallback to secondary proxy nodes)
-   NX-2728 (Update interface configuration when a node with an agent is rebooted)
-   NX-2732 (Server attempts TCP ping for nodes behind proxy)

* Wed Mar 26 2025 Alex Kirhenshtein <alk@netxms.org> - 5.1.5-1
- VNC detection during configuration poll can be disabled
- System access rights included into user ACL report
- Fixed bugs in NXSL script conversion to V5 format
- Fixed file handle leak in SSH subagent
- Fixed bug in configuration export
- Fixed issues:
-   NX-2712 (Scripted thresholds triggers activation event repeatedly)
-   NX-2714 (Status of interface not propagated to circuit)
-   NX-2726 (Web API call causes server crash)

* Mon Mar 03 2025 Alex Kirhenshtein <alk@netxms.org> - 5.1.4-1
- Agent uses Windows Installer API instead of launching msiexec.exe for installing .msi and .msp packages
- New Windows agent metric System.IsRestartPending
- Improved server performance when launching multiple external actions
- MIB Explorer added to "Tools" perspective
- Fixed incorrect parsing of 32 bit agent installer names when adding package to package manager
- Changed IPv4 address parser - now it only accepts canonical form (4 decimal numbers separated by dots)
- Correct handling of network mask /31 on peer-to-peer interfaces
- Node sub objects like Interface will not be shown on Infrastructure perspective if they do not have parent shown in the same tree
- Added dBm and rpm DCI units to no multipliers list
- Fixed tab priority for multiple built in views
- Fixed problem when newly added DCI were not shown on Network Map (links, DCI containers)
- Fixed broken autobind during node configuration poll
- Fixed issues:
-   NX-2645 (Remember perspective splitter position)
-   NX-2684 (Remove hardcoded license id from the nxlicmgr)
-   NX-2690 (Migration from Timescale to regular Postgres fails on win\_event\_log table)
-   NX-2696 (View options in Data Collection does not show actual state of Use Multipliers checkbox)
-   NX-2699 (Show value of os.name in nxmc's About dialog)
-   NX-2701 (Automatic DB unlock fails because GetLocalIpAddr() may return different address)
-   NX-2705 (NXSL split string with trim option)
-   NX-2711 (scheduled_tasks column is out of range for type integer)

* Mon Dec 16 2024 Alex Kirhenshtein <alk@netxms.org> - 5.1.3-1
- Fixed critical bug in SNMP trap receiver
- Server checks for other possible SNMP credentials during configuration poll if node marked as SNMP unreachable
- Image attributes in Markdown viewer
- Fixed bug in counter reset detection
- Fixed issues:
-   NX-2685 (nxshell asks for password while using properties file)

* Mon Dec 16 2024 Alex Kirhenshtein <alk@netxms.org> - 5.1.2-1
- Server performance and memory usage optimization when polling multiple SNMP devices
- Limit routing table scans during SNMP device configuration poll
- Optimized memory usage in InfluxDB driver
- Server startup time improved
- Added server configuration option "Client.MinVersion"
- Improved Markdown viewer
- InfluxDB driver options for validation and correction of DCI values being sent
- Fixed issues:
-   NX-2635 (Predefined graphs perspective not working in web UI)
-   NX-2640 (Add more detailed stats on pollers to debug console)
-   NX-2647 (On node deletion interfaces under circuit objects are not deleted)
-   NX-2649 (Issues with "move to another container" context menu on interfaces)
-   NX-2650 (Add new hotkey in "execute server script" for "clear output+run script")
-   NX-2653 (Can not pin Data Collection tab which is in edit mode)
-   NX-2657 (IllegalStateException in nxmc log)
-   NX-2660 (Add method to read little-endian 4 byte float value from ByteStream)
-   NX-2661 (Issues with loading image of DCI image element of map)
-   NX-2669 (Add internal table with node's interfaces)
-   NX-2672 (Kiosk mode issues)
-   NX-2673 (Table DCI column querying not working, if metric has no leading dot)
-   NX-2675 (Add NXSL methods to handle markdown comments correctly)
-   NX-2676 (Issues with comment tab creation and modification on object)

* Wed Nov 20 2024 Alex Kirhenshtein <alk@netxms.org> - 5.1.1-1
- Improved server performance
- Improved wireless controller bridge for HFCL
- MS SQL database driver no longer requires SQL Server Native Client (can use SQL Server ODBC driver v13, v17, or v18 instead)
- Added driver for Huawei LAN switches
- Updated driver for Dell switches
- Updated driver for Qtech switches
- Added internal metrics Server.ObjectCount.AccessPoints and Server.ObjectCount.Interfaces
- New NXSL functions Math::Average, Math::MeanAbsoluteDeviation, and Math::StandardDeviation
- nxdbmgr can do in-place conversion from standard PostgreSQL schema to TimescaleDB
- Fixed server crash on receiving SNMP trap
- Fixed bug in database initialization script
- Fixed task scheduler performance issues
- Removed "Delete" button form object upper bar
- Fixed issues:
-   NX-2629 (Can not clone an object tool)
-   NX-2630 (Not all the Markdowns are functioning)
-   NX-2631 (In-place migration from standard PostgreSQL to TimescaleDB)
-   NX-2632 (Inconsistency in asset management schema enum field definition)
-   NX-2633 (Text not fully displayed in button)
-   NX-2637 (Circuit class functionality)
-   NX-2639 (Incorrect log message for Mattermost driver)
-   NX-2642 (Add alarm_state_changes and certificate_action_log tables to nxdbmgr -Z all)

* Sat Nov 02 2024 Alex Kirhenshtein <alk@netxms.org> - 5.1.0-1
-  New automatic map type "hybrid topology"
-  New object class "Circuit"
-  Only read access is needed for dashboard context object for scripting dashboard elements
-  Reading of FDB moved to network device drivers to allow better handling of devices not following standards
-  Peer information on interfaces can be set and cleared manually
-  Added down since nxsl parameter to access point
-  Vlans view merged in to the Ports view
-  Added option to show physical links on L2 ad-hoc map
-  L2 predefined map will not cache results, only ad-hock map results are cached
-  More accurate ad-hoc IP topology maps
-  Unreachable node will be tested for all protocols in each configuration poll
-  Use inetCidrRouteTable, ipCidrRouteTable, and ipForwardTable in addition to ipRouteTable to get routing information via SNMP
-  EtherNet/IP added as DCI data source
-  Improved web UI login pages
-  Separate "Comments" view for objects
-  Templates perspective can be configured to show nodes under assigned templates
-  New attributes in NXSL class "InetAddress" ("isSubnetBase", "isSubnetBroadcast", "subnet")
-  New NXSL function "CalculateDowntime"
-  New method "calculateDowntime" in NXSL class "NetObj"
-  Other UI usability improvements
-  Fixed session agent compatibility issues on Windows 11
-  Optional DCI event "all thresholds deactivated"
-  DCI data type after transformation can be configured separately from input data type
-  New scheduled task handler Agent.ExecuteCommand
-  Improved network map multi link spacing
-  New action System.TerminateUserSession in Windows agent
-  Fixed network map object lable sacling zoom in/zoom out
-  Fixed issues:
-    NX-253 (Configurable label for Y axis on line charts)
-    NX-834 (DCI Table scroll position in dashboard is reset during refresh)
-    NX-968 (Remove Peer from unmanaged interface)
-    NX-1118 (Add "hide link labels" option for network map dashboard elements)
-    NX-1200 (New object group - Circuits)
-    NX-1288 (Fix selection colors in syslog monitor)
-    NX-1414 (Support for ipCidrRouteTable)
-    NX-1465 (When MIB browser opened, unfold tree and select longest match of device's SNMP object ID)
-    NX-1617 (Show comments window only if comment present)
-    NX-1958 (Support custom font for Label in Dashboard)
-    NX-1973 (Add ability to manually specify a peer for an interface)
-    NX-2034 (Use RENAME COLUMN on SQLite newer than 3.25.0)
-    NX-2353 (Add hotkey to start search in "Search IP address" view)
-    NX-2371 (Separate data types for raw and transformed DCI values)
-    NX-2439 (Implement agent table System.InstalledProducts for ArchLinux)
-    NX-2458 (Add option to nest context dashboard in dashboard)
-    NX-2461 (Smart algorithm for processing counter32/64 roll-over)
-    NX-2488 (Use caching when using web service requests in NXSL)
-    NX-2512 (Not able to import columns for table DCI with origin=script)
-    NX-2517 (Linux agent can crash if some CPUs are disabled)
-    NX-2528 (Markdown Support in Object Comment Sections)
-    NX-2531 (Ability to disable server actions in EPP)
-    NX-2533 (NXSL global variable that contains object tool input field values)
-    NX-2535 (Replace drop down with radio buttons in EPP rule Downtime Control)
-    NX-2538 (Add ability to use IPv4 style netmask in network discovery target properties)
-    NX-2540 (Add $map object for use in map filter script)
-    NX-2541 (All EPP actions should be executed asynchronously)
-    NX-2542 (Add syslog metadata to generated events)
-    NX-2544 (New agent metrics for counting online and offline CPUs)
-    NX-2545 (Exporting a template with big file in a policy causes nxmc to close)
-    NX-2552 (Exception in desktop UI)
-    NX-2562 (Add pollingScheduleType attribute to DCI object)
-    NX-2566 (List of packages is not read correctly on linux systems where alien is installed)
-    NX-2574 (nxevent and nxaevent utilities do not support named event parameters)
-    NX-2580 (Configurable default time range for ad-hoc line charts)
-    NX-2584 (Change network map edit mode to network map lock mode)
-    NX-2586 (Export all to CSV not working in data collection configuration view)
-    NX-2593 (Add option to use properties file for NXShell)
-    NX-2596 (Unable to create zone via Web API)
-    NX-2597 (Log PATH and LD_LIBRARY_PATH values on agent startup)
-    NX-2598 (Generate event when all thresholds of a DCI are rearmed)
-    NX-2602 (Audit log not available in context menu for some objects)
-    NX-2606 (no id ranges possible in Configuration->Windows event log parser)
-    NX-2613 (Show gray "Any" in "source objects" list, if it's empty)
-    NX-2617 (Show info in EPP rule that "Accept correlated events" is checked)
-    NX-2618 (Server crash when file upload task configuration is invalid)
-    NX-2619 (SQL insert into nodes failed)
-    NX-2620 (System.ProcessList truncates the full process name or path)
-    NX-2621 (Add "Line chart" item in context menu of map link)

* Thu Sep 05 2024 Alex Kirhenshtein <alk@netxms.org> - 5.0.8-1
-  Fixed error in web console on package deployment
-  Implemented refresh for Event Processing Policy view
-  Fixed Arp Cache view refresh when data is not available
-  Implemented find mac in Web APIs
-  NXSL function "trace" handles objects and arrays in a same way as "print"
-  New methods "print" and "trace" in NXSL class "Table"
-  Added workaround for incorrect LLDP information returned by Alpha Bridge switches
-  Fixed bug in network map link styling script processing
-  Fixed issues:
-    NX-1311 (Table DCIs ignoring table configuration)
-    NX-2567 (ExternalMetricProvider does not work on Windows)
-    NX-2570 (Use monotonic clock instead of system time for calculating agent uptime)
-    NX-2572 (Problem creating PostgreSQL database during installation on Windows)

* Thu Aug 15 2024 Alex Kirhenshtein <alk@netxms.org> - 5.0.7-1
- Server configuration option to enable agent tunnel binding using only tunnel's source IP address
- Fixed incorrect Windows Remote Desktop session color depth reported by agent
- Fixed buffer overflow for IPv6 IP addresses print in log
- Fixed top level object display issues in "Infrastructure" perspective
- Fixed issues:
-   NX-387 (Tool to read current (loaded) agent config)
-   NX-937 (Copy DCI value from object overview)
-   NX-2206 ("Package Deployment Monitor" should be resorted when status of any deployment changes)
-   NX-2549 (Exception in AlarmNotifier)
-   NX-2551 (Desktop UI show same warning in alarm viewer multiple times)
-   NX-2553 (New agent action - show running configuration)
-   NX-2557 (Exception in WebUI)
-   NX-2559 (Line colors and time frame not saved when double-clicking graphs in Performance tab)
-   NX-2561 (Object query hangs on script errors)

* Mon Aug 05 2024 Alex Kirhenshtein <alk@netxms.org> - 5.0.6-2
- libjq added to dependencies

* Wed Jul 17 2024 Alex Kirhenshtein <alk@netxms.org> - 5.0.6-1
- Added notification channel driver for Mattermost
- Topic support in notification channel driver for Telegram
- Fixed incorrect client IP address reported iby Windows agent in table System.ActiveUserSessions
- Fixed bug in output of nxget -U
- Fixed web UI crash when opening dashboard in kiosk mode
- Fixed issues:
-   NX-2550 (Errors in desktop client log (Widget is disposed))

* Fri Jun 28 2024 Alex Kirhenshtein <alk@netxms.org> - 5.0.5-1
- L2 network map seeds with no SNMP or L2 data will not prevent network map from update
- Server performance improvements
- Server actions of types "agent command" and "SSH command" executed asynchronously (partial fix for NX-2541)
- Fixed server crash during LDAP synchronization
- Subnets bound to containers correctly displayed in infrastructure perspective
- Predefined maps with default size and background image resized automatically to be no less than image size

* Tue Jun 11 2024 Alex Kirhenshtein <alk@netxms.org> - 5.0.4-1
- New SNMP DCI option "Interpret raw value as IPv6 address"
- Added driver for GE MDS Orbit devices
- Added driver for EtherWan switches
- Added driver for Siemens RuggedCom switches
- Mikrotik driver reports RSSI for wireless clients
- RSSI is displayed in "Wireless Stations" view
- Added "move object" item to object context menu
- Optional context selector for dashboards in dashboard perspective
- Seed node propery page removed for custom network maps
- Fixed server crash when accessing alarm category list from NXSL
- Fixed drawing issues of line charts with logarithmic scale
- Fixed incorrect line numbers in NXSL error messages
- Fixed bug in "Go to object" action in UI
- Fixed bug in D-Link driver
- Fixed interface utilization information sychronization
- Fixed network map color source selection
- Fixed historical line chart pop-out on web
- Fixed save of network map object position
- Fixed tables display glitch on Windows
- Fixed data type of configuration variable "Objects.NetworkMaps.UpdateInterval"
- Fixed issues:
-   NX-2489 (Read list of performance counters only when needed)
-   NX-2536 (SNMP DCI "interpret raw value as MAC address" does not support EUI-64)
-   NX-2537 (Double links on maps)

* Wed May 15 2024 Alex Kirhenshtein <alk@netxms.org> - 5.0.3-1
- Notification channel driver "Shell" escapes single quote character during exec-type command line expansion
- Priority inclusion rules in UI element filter
- Macro expansion in API call executeLibraryScript works for all object classes
- Improved handling of large number of simultaneous ICMP ping requests
- Fixed bug in database upgrade procedure
- Fixed deadlock in web UI
- Fixed issues:
-   NX-2521 (ICMP.PacketLoss internal DCI collects 0 after server restart)
-   NX-2529 (Option to enable/disable Version Number on Web interface)

* Tue May 07 2024 Alex Kirhenshtein <alk@netxms.org> - 5.0.2-1
- Fixed bug in database upgrade procedure
- Fixed "pin to pinboard" in UI

* Fri May 03 2024 Alex Kirhenshtein <alk@netxms.org> - 5.0.1-1
- Fixed bug in database upgrade procedure
- Added CSV export in alarm viewer and agent tunnel manager

* Wed May 01 2024 Alex Kirhenshtein <alk@netxms.org> - 5.0.0-1
- Improved network maps
- Added network map link styling script
- Delegate access option that allows read access to network maps without full read access to objects on a map
- Reworked monitoring of wireless access points and controllers
- Major overhaul of sensor objects
- Many NXSL function deprecated in favor of object methods
- Improved NXSL classes and functions for date/time handling
- Add option to check alarm details from alarm log view
- Log parser rules can define metrics that are populated from match data
- Special NXSL return codes for data collection and transformation scripts (DataCollection::ERROR, DataCollection::NOT_SUPPORTED, DataCollection::NO_SUCH_INSTANCE)
- New NXSL function FindAccessPointByMACAddress
- New NXSL function GetMappingTableKeys
- "Stop" function in script executor view
- Desktop client can reconnect automatically after short connectivity loss
- New agent metric File.Hash.SHA256
- New agent list and table Net.IP.Neighbors
- Index property displayed in MIB browser
- Root object can be set for object query
- Improved SNMP trap processing performance
- New log parser file option "removeEscapeSequences"
- Added peer certififcate verification issue tracker integration
- Housekeeper scripts (NXSL and SQL)
- Improved REST API
- Introduces new object class "Collector"
- Downtime log controlled by EPP
- Fixed issues:
-   NX-797 (Automatic reconnect of management console)
-   NX-1790 (Drag-n-dropped object are positioned to wrong place when map is scrolled down or right)
-   NX-1870 (Representation of float DCI that gets string data as input)
-   NX-1935 (Introduce hook script on map regeneration with ability to set link names)
-   NX-2006 (Remove example event templates (code 4000-4011) from database)
-   NX-2076 (Raw value should be always displayed as string)
-   NX-2292 (Automatic maps should not include nodes that are connected through a node that was excluded by filter script)
-   NX-2323 (Make parameters in all events named)
-   NX-2343 (Several changes in NXSL syntax in v 5.0)
-   NX-2375 (Use "varchar(max)" instead of "text" on Microsoft SQL Server)
-   NX-2403 (Add support for AES-192 and AES-256 in SNMPv3)
-   NX-2444 (On demand background external metrics)
-   NX-2455 (Ability to check TLS.Certificate.\* for protocols with STARTTLS command)
-   NX-2481 (Add ability to manually poll network map generation)
-   NX-2507 (Add ability to cancel timers from NXSL)
-   NX-2520 (Remove "Channel name" selector from "Send notification" dialog)
-   NX-2523 (New agent metric Process.MemoryUsage (percentage of memory used by process))
-   NX-2524 (Option to disable threshold without deleting it)
-   NX-2525 (Add the ability to specify multiplier values in threshold)
-   NX-2526 (When editing a template with a DCI without instance to use instance - DCI becomes unsupported)

* Mon Apr 15 2024 Victor Kirhenshtein <victor@netxms.org> - 4.5.6-1
- Fixed bug in background task scheduler
- Fixed bug in reporting access control
- Fixed minor memory leak in server
- Fixed event storm detection event generation
- Fixed incorrect notification popup size calculation in user agent
- Fixed bug in NXSL function CreateUserAgentNotification
- Improved housekeeper throttling logic
- User-defined scripts for housekeeper
- Object context menu available in alarm view
- Call for DCI status change added to web API

* Mon Apr 01 2024 Victor Kirhenshtein <victor@netxms.org> - 4.5.5-1
- Fixed scheduled file upload
- Fixed policy apply on object selection change
- Fixed custom attribute conflict propagation and conflict removal
- Fixed agent crash on empty output from external table provider
- Fixed bug in pin/popup agent file view
- Updated OPC UA subagent dependencies
- New agent metrics System.CurrentTime.ISO8601.Local, System.CurrentTime.ISO8601.UTC, and System.TimeZoneOffset
- Bundled zlib updated to latest version
- Print exception trace replaced by error logging
- Disable walk action on root object in mib browser
- Business service polls can be disabled or will not be executed if object is unmanaged
- Added peer certificate verification for notification channels
- Fixed issues:
-   NX-2511 (In repeating events, you can specify no more than 5 characters, sometimes more is needed)
-   NX-2516 (CURLAUTH_NEGOTIATE in not available in libCURL 7.29.0)

* Thu Mar 07 2024 Victor Kirhenshtein <victor@netxms.org> - 4.5.4-1
- Improved Juniper driver
- Improved integration with ticketing system Redmine
- Fixed build errors on Solaris 11.4 with Solaris Studio 12.6
- Fixed memory leak in web UI (server side)
- Fixed some server performance issues
- Fixed issues:
-   NX-2492 (Custom attribute inheritance conflict not detected)
-   NX-2515 (Inherited object custom attributes not deleted from children)

* Fri Feb 16 2024 Victor Kirhenshtein <victor@netxms.org> - 4.5.3-1
- Fixed server crash during passive network discovery
- Fixed bug in dashboard chart data source editor
- Fixed bug in TCP proxy session setup
- Fixed issues:
-   NX-2509 (productVersion does not display value correctly with Ethernet-IP)

* Thu Feb 08 2024 Victor Kirhenshtein <victor@netxms.org> - 4.5.2-1
- Fixed server crash on client session disconnect
- Fixed updated issues in new web UI
- Cosmetic fixes in UI
- Fixed issues:
-   NX-2490 (Server tries to read from tdata_xxxx table when TimescaleDB is used as backend)
-   NX-2502 (nxagentd uses UDP port 4700 to exchange hearthbeat messages and listens on address 0.0.0.0)

* Wed Feb 07 2024 Alex Kirhenshtein <alk@netxms.org> - 4.5.1-1
- Driver for Edgecore enterprise switches
- Driver for HPE Aruba Networking switches and wireless controllers
- Chart height in performance view automatically adjusted to accomodate large legend
- New NXSL class "MacAddress"
- Attribute "state" of NXSL class "AccessPoint" renamed to "apState" (to avoid conflict with attribute "state" from parent class)
- Context object views can be hidden
- Configurable timeout for client session first packet
- Improved VLAN handling by generic driver
- Updated Eltex driver
- Fix missing object synchronization for ad-hock maps (drill down)
- Fixed server crash when interface list cannot be read from SNMP device and option to ignore interfaces in NOT PRESENT state is on
- Fixed bug in EPP rule copying
- Fixed line numbering bug in desktop UI script editor
- Fixed issues:
-   NX-2491 (Add alarm category attribute to NXSL alarm class)
-   NX-2493 (Activation / Deactivation event not shown in threshold editor)

* Mon Dec 25 2023 Alex Kirhenshtein <alk@netxms.org> - 4.5.0-1
- XPath can be used for querying XML-based web services
- New NXSL operation "?." (safe dereference)
- New method "join" in NXSL arrays
- Server-side custom attributes (not visible by clients)
- Additional argument in NXSL method createSNMPTransport to control if it should fail when node is marked as unreachable via SNMP
- Updated drivers for Eltex and TP-Link switches
- Added agent metric Agent.LocalDatabase.FileSize
- Fixed internal metrics PollTime.\*
- Fixed issues:
-   NX-1409 (Implement separate access right for editing object comments)
-   NX-2412 (Separate access right for editing agent configuration file)
-   NX-2440 (Wildcard imports in NXSL)
-   NX-2275 (Option for ignoring interfaces in NOT PRESENT state)
-   NX-2485 (XPath support in web service queries)
-   NX-2487 (Any changes to object from UI or via Java API wipe out responsible users list)

* Fri Dec 08 2023 Alex Kirhenshtein <alk@netxms.org> - 4.4.5-1
- Improved SNMP proxy performance under heavy load
- Added limit on number of nested NXSL VMs (to prevent accidential infinite loop of script execution)
- Fixed server crash on polling TP-Link switches
- Fixed bug in dashboard element "status indicator"
- Fixed bug in status map view
- Fixed bug in database manager check function
- Fixed "Failed to register resource" error in web UI
- Fixed database import/migration to TimescaleDB
- Java components switched to logback 1.3.13 (fixes CVE-2023-6378)
- Fixed issues:
-   NX-2465 (List of saved queries in Tools->Find Object is not updated when query list is altered in Configuration)
-   NX-2479 (Misleading error messages when loading properties for root objects)

* Tue Nov 28 2023 Alex Kirhenshtein <alk@netxms.org> - 4.4.4-1
- New methods in NXSL class "InetAddress": contains, equals, inRange, sameSubnet
- Constructor for NXSL class "InetAddress" accepts mask length as second argument
- Fixed incorrect ICMP polling if ICMP proxy set on node level
- Improved topology discovery on TP-Link devices
- Improved driver for DLink devices
- Added driver for TP-Link devices
- Added driver for Eltex devices
- Added driver for Q-tech devices
- nxencpasswd can read password from terminal
- GUI clients built with patched version of simple-xml (fixes CVE-2017-1000190)
- Fixed deadlock after login in legacy web UI
- Fixed issues:
-   NX-2431 (Implement agent list Net.IP.RoutingTable for AIX)
-   NX-2478 (Named function parameters does not work for entry points)

* Thu Nov 02 2023 Alex Kirhenshtein <alk@netxms.org> - 4.4.3-1
- Package deployment can be scheduled
- Server-side macro expansion in package deployment command
- Use compact JSON format when saving events to database
- Improved event processing performance
- Improved NXSL function "random"
- New event processing macros %d (DCI description), %D (DCI comments), %L (object alias), and %C (object comments)
- Added driver for FortiGate devices
- Fixed server crash during execution of delayed EPP action
- Fixed server crash when processing interfaces with 8 byte MAC address
- Fixed session disconnect handling in new management client application
- Fixed bug in physical disk information reading on Windows
- Fixed bug in SSH key store
- Improved debug logging
- Minor fixes and improvements in new management client application
- Fixed issues:
-   NX-1063 (Interface icon is incorrect)
-   NX-2224 (Command history in nxadm)
-   NX-2446 (Increase timeout for agent tunnel binding)
-   NX-2463 (Add metric to measure execution time of background queries in dbquery subagent)
-   NX-2467 (Allow to execute same action multiple times in one EPP rule)
-   NX-2468 (NetworkService.Status SMTP call to curl_easy_perform failed (56: Command failed: 502))
-   NX-2469 (Empty "Parameters" line should be interpreted as no arguments in Execute Script)
-   NX-2471 (Add agent list and table to list physical disks)
-   NX-2475 (netsvc: ServiceCheck.SMTP() uses VRFY command, which is disabled on most servers)

* Mon Sep 04 2023 Alex Kirhenshtein <alk@netxms.org> - 4.4.2-1
- Server checks interface speed during status poll and generates event if it changes
- Improved Cambium device driver
- Added driver for Hirschmann switches
- Implemented implicit import for constants in NXSL
- NXSL implicit import does not add non-referenced functions and constants from imported module
- Context action "Change expected interface state" implemented in new GUI client
- Context action "Clone network map" implemented in new GUI client
- Masked credentials in "Network Credentials" view
- Fixed bugs in TCP proxy session closure handling (server and agent side)
- Fixed bug in parsing XML content returned by web service
- Fixed template apply/remove in new GUI client
- Fixed server crash when network map uses physical link with non existing rack
- Fixed audit log writing on object move
- Fixed issues:
-   NX-2410 (Notification driver is locked during retry waiting period)
-   NX-2432 (Query interface speed when status poll detects that interface goes up)
-   NX-2441 (Auto-focus on Two-Factor input on WebUI)
-   NX-2442 (Maintenance predefined time)
-   NX-2449 (Unexpected SYS_DUPLICATE_IP_ADDRESS generation)
-   NX-2450 (microhttpd presence is not detected correctly)
-   NX-2451 (GetDCIValue() should return same data type as set in DCI properties)
-   NX-2452 (Agent on Windows returns only one software inventory record when multiple versions of same software are installed)

* Wed Jul 26 2023 Alex Kirhenshtein <alk@netxms.org> - 4.4.1-1
- Improved support for LLDP-V2-MIB
- Server can use both LLDP-MIB and LLDP-V2-MIB if supported by device
- Server saves SNMPv3 context engine ID alongside authoritative engine ID to avoid unnecessary engine ID discovery
- NXSL function GetDCIValues can be used to retrieve raw DCI values
- Added method "enableWinPerfCountersCache" to NXSL class "Node"
- Custom timeouts for external metric providers in agent
- Fixed incorrect display of line chart series with "Invert values" option
- Fixed database upgrade procedure (zone UIN update)
- Fixed memory leak in subagent "netsvc"
- Fixed bug in NXSL function FormatMetricPrefix
- Added workaround for "unexpected eof" OpenSSL error reported by web service calls to some servers
- Minor fixes in asset management
- Minor fixes and improvements in new management client application
- Fixed issues:
-   NX-2407 (Add the ability to duplicate server action in action manager)
-   NX-2414 (nxdbmgr should ignore data for deleted DCIs if there's record in dci_delete_list for that DCI)
-   NX-2415 (Legend text color is ignored in the nxmc console)
-   NX-2419 (When log file monitoring with wildcards is used, data right after file creation might be skipped)
-   NX-2428 (Cannot import configuration if threshold activation or deactivation event tags are missing or empty)
-   NX-2434 (Add option to set user, password as a parameters for IMAP and SMTP)
-   NX-2435 (0 is not shown on Y scale in graphs)

* Wed Jun 28 2023 Alex Kirhenshtein <alk@netxms.org> - 4.4.0-1
- "Trusted devices" in two-factor authentication
- Scrollable dashboards
- Native Modbus TCP support
- Arguments can be passed to script called via script macro
- Indirect function calls in NXSL
- Interface table in agents
- Linux agent can report interface aliases
- Improved dashboard elements "Pie Chart" and "Gauge"
- New macro {node-name} in DCI performance view configuration
- Added Query table columns for SNMP Table DCI
- Spanning Tree port state for interfaces collected at status poll
- System event for STP port state change
- Improved configuration import
- Fixed issues:
-   NX-457 (Support for multiple tile providers)
-   NX-696 (Condition status reset to UNKNOWN on change)
-   NX-875 (More info on per-node basis on polls for that node)
-   NX-935 (Scrollbar in Dashboards)
-   NX-1014 (Correct names of "Remove" menu items to "Remove from node" or "Remove from template")
-   NX-1232 (Tool for simplified SNMP tables configuration)
-   NX-1598 (Rename column "submap_id" in table "object_properties")
-   NX-1613 (Object state icon not shown in Template -> Remove)
-   NX-2067 (Add a hotkey to save policies. Ctrl+S)
-   NX-2244 (Have ability in the UI to jump to specific DCI from check)
-   NX-2294 (Add server setting to prefer IPv4 address when resolving node hostname)
-   NX-2295 (Use System.ActiveUserSessions agent list to display "User sessions" in management client)
-   NX-2317 (Add parameters to threshold activation events with additional information on triggered threshold)
-   NX-2357 (Create events for invalid object identifiers in EPP rules)
-   NX-2364 (Add option to request 2FA authorization less frequently)
-   NX-2370 (Use libedit for shell-style tools)
-   NX-2372 (Show DCI comments in Data Collection / Last Values view)
-   NX-2373 (Make DCI comments available in alarms generated from threshold violation events)
-   NX-2384 (Store and display event message in active threshold)
-   NX-2391 (Not possible to set correct zone for cluster)
-   NX-2392 (ARP table view for nodes)
-   NX-2397 (Cluster that is in another zone still belongs to the zone with Zone UIN=0)
-   NX-2420 (Add explicit option for log parser to follow symlinks)
-   NX-2422 (Keep separate session for each node in MIB explorer in new Management Client)
-   NX-2424 (Add information about user login failure (2FA issue, etc) to audit log)

* Fri May 26 2023 Alex Kirhenshtein <alk@netxms.org> - 4.3.7-1
- Fixed bug in reading topology information from LLDPv2 MIB
- Small fixes and improvements in new management client application
- Fixed issues:
-   NX-2253 (Actual repeat count should be passed to event in log file monitoring when reset repeat count is true)
-   NX-2418 (Log file monitoring does not work properly with symlinks)
-   NX-2421 (Invalid time format in log parser configuration can cause agent crash)

* Mon May 08 2023 Alex Kirhenshtein <alk@netxms.org> - 4.3.6-1
- Correctly handle FDB record type "secure"
- Improved driver for Cambium devices
- Fixed bug in handling /32 addresses during network discovery
- Fixed bug in flood notification processing in Telegram driver
- Fixed server crash caused by timeout during file transfer to agent
- Fixed bug in SNMP codepage handling
- Fixed bar gauge dashboard element drawing issue
- Small fixes and improvements in new management client application

* Fri Apr 21 2023 Alex Kirhenshtein <alk@netxms.org> - 4.3.5-1
- Fixed bug in X.509 certificate subject and issuer decoding
- Agent tunnel listener will not start if server certificate is not loaded
- Fixed WEB service configuration import with multiple headers
- Fixed login issues in new web UI
- Small fixes and improvements in new management client application
- Fixed issues:
-   NX-2272 (Session is not closed if user cancel 2FA auth initialization)
-   NX-2276 (Warn user when adding too wide mask to active discovery)
-   NX-2388 (Modify default templates - filesystem with type "ahafs" should be excluded from discovery)
-   NX-2404 (Integer division by zero in NXSL crashes server)
-   NX-2406 (Entering maintenance mode on cluster does not trigger maintenance mode on nodes within cluster)

* Thu Apr 06 2023 Alex Kirhenshtein <alk@netxms.org> - 4.3.4-1
- Fixed bug in ICMP ping implementation introduced in 4.3.3
- Added agent configuration option for setting file mode creation mask (umask)
- Bundled SQLite updated to version 3.41.2
- Multiple fixes and improvements in new management client application

* Wed Mar 29 2023 Alex Kirhenshtein <alk@netxms.org> - 4.3.3-1
- Improved database migration procedure when TimescaleDB is target (GitHub issue 83)
- Fixed bug in handling "verify-peer" option for network service metrics
- Fixed server crash when doing RADIUS authentication using MS-CHAP
- Fixed columns for 'Find switch port' search result
- Added additional information to debug message about event with incorrect source id
- Added ZoneUIN for Cluster's overview page
- Small fixes and adjustments to new management client
- Close DCI config view message not shown on DCI copy
- Dashboard element "Table Value" works in context dashboards
- Fixed issues:
-   NX-2387 (SQL errors when saving OSPF neighbor list)

* Thu Mar  2 2023 Alex Kirhenshtein <alk@netxms.org> - 4.3.2-1
- Fixed stacked line charts in new UI
- Fixed timeout inconsistencies in netsvc subagent
- Added web API calls for managing alarm comments
- More functionality migrated to new management client
- Fixed issues:
-   NX-677 (Dashboard editor: accelerators are duplicated in Line chart -> Data sources)
-   NX-2377 (Copy-paste of rules not working in EPP editor)
-   NX-2348 (Show active threshold event name in Last Values)
-   NX-2376 (Agent restart is not working correctly on RedHat based Linux OS)
-   NX-2379 (REST API to force poll DCI)
-   NX-2383 (Ignore systemd synthetic records when resolving node IP address to hostname)

* Fri Feb 10 2023 Alex Kirhenshtein <alk@netxms.org> - 4.3.1-2
- "Execute server command" object tool crash fixed

* Thu Feb 09 2023 Alex Kirhenshtein <alk@netxms.org> - 4.3.1-1
- Fixed database schema upgrade on Microsoft SQL Server
- Fixed issues with network service checks using netsvc subagent as a replacement for portcheck subagent
- Fixed bug in external table provider command execution
- Dashboard element "Availability Chart" is working again
- Mikrotik driver correctly handles server settings for using ifXTable and interface aliases
- Fixed VLAN configuration reading bug in Juniper driver
- Multiple fixes and improvements in new management client application
- Cosmetic fixes in Windows agent installer
- Fixed issues:
-   NX-808 (NXSL error message should include module name)
-   NX-2222 (Interface alias duplicated in UI if Objects.Interfaces.UseAliases set to "concatenate name with alias")
-   NX-2345 (Copy to Clipboard and Save as image... buttons no longer exist in WebUI in line chart window)
-   NX-2374 (Template auto unbind grace period handled incorrectly)

* Thu Feb 02 2023 Alex Kirhenshtein <alk@netxms.org> - 4.3.0-2
- Default agent's config fixed - SubAgents moved to correct section

* Thu Jan 26 2023 Alex Kirhenshtein <alk@netxms.org> - 4.3.0-1
- Upstream updated to 4.3.0
- Subagents ecs and portcheck are superseded by netsvc and removed

* Tue Dec 06 2022 Alex Kirhenshtein <alk@netxms.org> - 4.2.461-1
- Upstream updated to 4.2.461

* Fri Nov 18 2022 Alex Kirhenshtein <alk@netxms.org> - 4.2.433-1
- Upstream updated to 4.2.433

* Tue Oct 04 2022 Alex Kirhenshtein <alk@netxms.org> - 4.2.355-1
- Upstream updated to 4.2.355
