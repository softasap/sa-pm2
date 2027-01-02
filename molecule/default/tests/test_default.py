import os

import testinfra.utils.ansible_runner

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')


def test_hosts_file(host):
    f = host.file('/etc/hosts')

    assert f.exists
    assert f.user == 'root'
    assert f.group == 'root'


def test_pm2_executable(host):
    pm2 = host.file('/usr/bin/pm2')

    assert pm2.exists


def test_pm2_dump_exists(host):
    # pm2 save ran during converge: the initial dump guards first boot
    f = host.file('/home/vagrant/.pm2/dump.pm2')

    assert f.exists
