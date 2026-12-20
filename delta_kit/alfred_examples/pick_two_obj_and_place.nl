agent1 is at loc_0. The hand of agent1 is empty.
The room has these receptacles:
- bed_1 (type bedtype) is at loc_1. It is empty.
- bed_2 (type bedtype) is at loc_2. In/on it: book_1, book_2, laptop_1, laptop_2, pillow_1.
- desk_1 (type desktype) is at loc_3. In/on it: book_3, bowl_2, bowl_3, keychain_1, mug_1, pen_2, pencil_1, statue_1, statue_2, statue_3.
- drawer_1 (type drawertype) is at loc_3. In/on it: creditcard_1, creditcard_2, pen_1.
- drawer_2 (type drawertype) is at loc_3. In/on it: cd_1, pencil_2.
- drawer_3 (type drawertype) is at loc_3. It is empty.
- garbagecan_1 (type garbagecantype) is at loc_4. In/on it: cd_2.
- laundryhamper_1 (type laundryhampertype) is at loc_5. It is empty.
- shelf_1 (type shelftype) is at loc_6. In/on it: alarmclock_1, alarmclock_2, bowl_1, cellphone_1, creditcard_3, desklamp_1, pen_3.
The objects have these properties:
- alarmclock_1 (type alarmclocktype): pickupable
- alarmclock_2 (type alarmclocktype): pickupable
- book_1 (type booktype): pickupable
- book_2 (type booktype): pickupable
- book_3 (type booktype): pickupable
- bowl_1 (type bowltype): pickupable, cleanable, coolable
- bowl_2 (type bowltype): pickupable, cleanable, coolable
- bowl_3 (type bowltype): pickupable, cleanable, coolable
- cd_1 (type cdtype): pickupable
- cd_2 (type cdtype): pickupable
- cellphone_1 (type cellphonetype): pickupable
- creditcard_1 (type creditcardtype): pickupable
- creditcard_2 (type creditcardtype): pickupable
- creditcard_3 (type creditcardtype): pickupable
- desklamp_1 (type desklamptype): toggleable
- keychain_1 (type keychaintype): pickupable
- laptop_1 (type laptoptype): pickupable
- laptop_2 (type laptoptype): pickupable
- mug_1 (type mugtype): pickupable, cleanable, heatable, coolable
- pen_1 (type pentype): pickupable
- pen_2 (type pentype): pickupable
- pen_3 (type pentype): pickupable
- pencil_1 (type penciltype): pickupable
- pencil_2 (type penciltype): pickupable
- pillow_1 (type pillowtype): pickupable
- statue_1 (type statuetype): pickupable
- statue_2 (type statuetype): pickupable
- statue_3 (type statuetype): pickupable
Each type of receptacle can contain these types of objects:
- bedtype: booktype, cellphonetype, laptoptype, pillowtype
- desktype: alarmclocktype, booktype, bowltype, cdtype, cellphonetype, creditcardtype, keychaintype, laptoptype, mugtype, penciltype, pentype, statuetype
- drawertype: booktype, cdtype, cellphonetype, creditcardtype, keychaintype, penciltype, pentype
- garbagecantype: cdtype, penciltype, pentype
- shelftype: alarmclocktype, booktype, bowltype, cdtype, cellphonetype, creditcardtype, keychaintype, mugtype, penciltype, pentype, statuetype
Your goal is to: put two alarmclock in desk.
