// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract DeviceManagement {
    struct Device {
        string name;
        string serial;
        string manufacturer;
        string owner;
        string date;
        bool exists; // ✅ new flag
    }

    mapping(string => Device) private devices;

    event DeviceRegistered(string name, string serial, string manufacturer, string owner, string date);

    function registerDevice(
        string memory _name,
        string memory _serial,
        string memory _manufacturer,
        string memory _owner,
        string memory _date
    ) public {
        devices[_serial] = Device(_name, _serial, _manufacturer, _owner, _date, true);
        emit DeviceRegistered(_name, _serial, _manufacturer, _owner, _date);
    }

    function getDevice(string memory _serial)
        public
        view
        returns (
            string memory name,
            string memory serial,
            string memory manufacturer,
            string memory owner,
            string memory date,
            bool exists
        )
    {
        Device memory d = devices[_serial];
        return (d.name, d.serial, d.manufacturer, d.owner, d.date, d.exists);
    }
}
