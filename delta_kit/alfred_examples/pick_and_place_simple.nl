agent1 is at loc_0. The hand of agent1 is empty.
The room has these receptacles:
- bed_1 (type bedtype) is at loc_1. In/on it: book_1, laptop_1, laptop_2, pillow_1, pillow_2.
- desk_1 (type desktype) is at loc_2. In/on it: book_2, bowl_1, cd_3, pencil_1, pencil_2, remotecontrol_1.
- drawer_1 (type drawertype) is at loc_3. It can be opened and is currently closed. In/on it: cd_2.
- drawer_2 (type drawertype) is at loc_4. It can be opened and is currently closed. In/on it: cellphone_1.
- drawer_3 (type drawertype) is at loc_4. It can be opened and is currently closed. In/on it: cellphone_2.
- garbagecan_1 (type garbagecantype) is at loc_5. It is empty.
- laundryhamper_1 (type laundryhampertype) is at loc_6. It is empty.
- shelf_1 (type shelftype) is at loc_7. In/on it: cd_1, pen_1.
- shelf_2 (type shelftype) is at loc_8. It is empty.
- sidetable_1 (type sidetabletype) is at loc_9. In/on it: alarmclock_1, alarmclock_2, alarmclock_3, creditcard_1, desklamp_1, keychain_1, pen_2, pen_3, pencil_3.
The objects have these properties:
- alarmclock_1 (type alarmclocktype): pickupable
- alarmclock_2 (type alarmclocktype): pickupable
- alarmclock_3 (type alarmclocktype): pickupable
- book_1 (type booktype): pickupable
- book_2 (type booktype): pickupable
- bowl_1 (type bowltype): pickupable, cleanable, coolable
- cd_1 (type cdtype): pickupable
- cd_2 (type cdtype): pickupable
- cd_3 (type cdtype): pickupable
- cellphone_1 (type cellphonetype): pickupable
- cellphone_2 (type cellphonetype): pickupable
- creditcard_1 (type creditcardtype): pickupable
- desklamp_1 (type desklamptype): toggleable
- keychain_1 (type keychaintype): pickupable
- laptop_1 (type laptoptype): pickupable
- laptop_2 (type laptoptype): pickupable
- pen_1 (type pentype): pickupable
- pen_2 (type pentype): pickupable
- pen_3 (type pentype): pickupable
- pencil_1 (type penciltype): pickupable
- pencil_2 (type penciltype): pickupable
- pencil_3 (type penciltype): pickupable
- pillow_1 (type pillowtype): pickupable
- pillow_2 (type pillowtype): pickupable
- remotecontrol_1 (type remotecontroltype): pickupable
Each type of receptacle can contain these types of objects:
- bedtype: booktype, cellphonetype, laptoptype, pillowtype
- desktype: alarmclocktype, booktype, bowltype, cdtype, cellphonetype, creditcardtype, keychaintype, laptoptype, penciltype, pentype, remotecontroltype
- drawertype: booktype, cdtype, cellphonetype, creditcardtype, keychaintype, penciltype, pentype, remotecontroltype
- garbagecantype: cdtype, penciltype, pentype
- shelftype: alarmclocktype, booktype, bowltype, cdtype, cellphonetype, creditcardtype, keychaintype, penciltype, pentype, remotecontroltype
- sidetabletype: alarmclocktype, booktype, bowltype, cdtype, cellphonetype, creditcardtype, keychaintype, laptoptype, penciltype, pentype, remotecontroltype
Your goal is to: put a alarmclock in desk.
