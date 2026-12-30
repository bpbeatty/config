Name:           bpbeatty-signing
Packager:       bpbeatty
Vendor:         bpbeatty
Version:        0.6
Release:        1%{?dist}
Summary:        Signing files and keys for bpbeatty
License:        MIT
URL:            https://github.com/bpbeatty/config

BuildArch:      noarch
Requires:       jq

Source0:        bpbeatty-signing.tar.gz

%global sub_name %{lua:t=string.gsub(rpm.expand("%{NAME}"), "^bpbeatty%-", ""); print(t)}

%description
Adds files and keys for signing bpbeatty images

%prep
%setup -q -c -T

%build
mkdir -p -m0755 %{buildroot}%{_datadir}/%{VENDOR}
mkdir -p -m0755 %{buildroot}%{_sysconfdir}/containers/registries.d
mkdir -p -m0755 %{buildroot}%{_sysconfdir}/pki/containers

tar xf %{SOURCE0} -C %{buildroot}%{_datadir}/%{VENDOR} --strip-components=1
tar xf %{SOURCE0} -C %{buildroot} --strip-components=2

# Remove policy.json from buildroot target so it does not conflict with ublue-os-signing
rm -f %{buildroot}%{_exec_prefix}/etc/containers/policy.json

%files
%dir %attr(0755,root,root) %{_datadir}/%{VENDOR}/%{sub_name}
%attr(0644,root,root) %{_datadir}/%{VENDOR}/%{sub_name}/%{_sysconfdir}/containers/registries.d/bpbeatty.yaml
%attr(0644,root,root) %{_datadir}/%{VENDOR}/%{sub_name}/%{_sysconfdir}/pki/containers/bpbeatty.pub
%attr(0644,root,root) %{_sysconfdir}/containers/registries.d/bpbeatty.yaml
%attr(0644,root,root) %{_sysconfdir}/pki/containers/bpbeatty.pub

%post
FRAGMENT="%{_datadir}/%{VENDOR}/%{sub_name}/%{_exec_prefix}/etc/containers/policy.json"
for policy in /etc/containers/policy.json /usr/etc/containers/policy.json; do
    if [ -f "$policy" ]; then
        tmp="$(mktemp)"
        jq -s '.[0] as $base | .[1] as $add | $base | .transports.docker = ($base.transports.docker + $add.transports.docker)' \
            "$policy" "$FRAGMENT" > "$tmp" && mv "$tmp" "$policy"
    fi
done

%postun
if [ "$1" -eq 0 ]; then
    for policy in /etc/containers/policy.json /usr/etc/containers/policy.json; do
        if [ -f "$policy" ]; then
            tmp="$(mktemp)"
            jq 'del(.transports.docker["ghcr.io/bpbeatty"])' "$policy" > "$tmp" && mv "$tmp" "$policy"
        fi
    done
fi

%changelog
* Wed Dec 30 2026 Brian Beatty <brian@27megahertz.com> - 0.6-1
- Merge policy.json fragment in %post to avoid file conflicts with ublue-os-signing

* Fri Jun 06 2025 Brian Beatty <brian@27megahertz.com> - 0.5
- Removed ublue stuff

* Thu Aug 08 2024 Kyle Gospodnetich <me@kylegospodneti.ch> - 0.4
- Moved policy.json back to /usr/etc/ temporarily

* Wed Aug 07 2024 Kyle Gospodnetich <me@kylegospodneti.ch> - 0.3
- Moved files from /usr/etc/ to /etc/

* Sat May 18 2024 qoijjj <129108030+qoijjj@users.noreply.github.com> - 0.2
- Add signature verification for toolbx images

* Sat Jul 22 2023 Brian Beatty <brian@27megahertz.com> - 0.1
- Add package for signing files and keys

