// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract DeviceLedger {

    struct Device {
        string name;
        string serial;
        string manufacturer;
        string owner;
        string manufactureDate;
    }

    mapping(string => Device) private devices;
    string[] private serialNumbers;

    event DeviceRegistered(string serial, string manufacturer, string owner);

    // ✅ Register new device
    function registerDevice(
        string memory name,
        string memory serial,
        string memory manufacturer,
        string memory owner,
        string memory manufactureDate
    ) public {
        require(bytes(devices[serial].serial).length == 0, "Device already exists!");

        devices[serial] = Device(name, serial, manufacturer, owner, manufactureDate);
        serialNumbers.push(serial);
        emit DeviceRegistered(serial, manufacturer, owner);
    }

    // ✅ Get device details by serial
    function getDevice(string memory serial) public view returns (
        string memory name,
        string memory manufacturer,
        string memory owner,
        string memory manufactureDate
    ) {
        require(bytes(devices[serial].serial).length != 0, "Device not found!");
        Device memory d = devices[serial];
        return (d.name, d.manufacturer, d.owner, d.manufactureDate);
    }

    // ✅ Get all registered serials
    function getAllSerials() public view returns (string[] memory) {
        return serialNumbers;
    }
}
