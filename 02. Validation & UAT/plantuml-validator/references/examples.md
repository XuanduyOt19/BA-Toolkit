# PlantUML Examples and Common Patterns

## CRUD Matrix Example

```plantuml
@startuml CRUD_Matrix

note as CRUD_Matrix
| Entity / Use Case | UC_Create | UC_Read | UC_Update | UC_Delete |
| :---------------- | :-------: | :-----: | :-------: | :-------: |
| User              |    C     |    R    |     U     |    D     |
| UserRole          |    C     |    R    |     U     |    -     |
| Permission        |    -     |    R    |     -     |    -     |
end note

@enduml
```

## ERD Example

```plantuml
@startuml ERD

!theme plain

entity "User" as User {
    *ID: bigint <<PK>>
    *username: varchar(50) <<UK>>
    *email: varchar(100) <<UK>>
    *passwordHash: varchar(255)
    *createdAt: datetime
    *updatedAt: datetime
}

entity "UserRole" as UserRole {
    *userID: bigint <<FK>>
    *roleID: bigint <<FK>>
    *assignedAt: datetime
    *assignedBy: bigint <<FK>>
}

User ||--o{ UserRole

@enduml
```

## Activity Diagram Example

```plantuml
@startuml Activity

start

:User inputs data;

if (Data valid?) then (yes)
    :Save to database;
    :Show success message;
else (no)
    :Show error message;
    stop
endif

:Redirect to list view;

stop

@enduml
```

## Use Case Diagram Example

```plantuml
@startuml UseCase

actor "Administrator" as Admin
actor "Regular User" as User

rectangle "System" {
    usecase "Manage Users" as UC1
    usecase "View Reports" as UC2
    usecase "Update Profile" as UC3
}

Admin --> UC1
Admin --> UC2
User --> UC3

@enduml
```

## Common Errors and Fixes

### 1. Double Asterisk Error

**Wrong:**
```plantuml
entity "User" as User {
    * **ID**: bigint <<PK>>
    * **username**: varchar(50)
}
```

**Correct:**
```plantuml
entity "User" as User {
    *ID: bigint <<PK>>
    *username: varchar(50)
}
```

### 2. Missing Tags

**Wrong:**
```plantuml
entity "User" as User {
    *ID: bigint <<PK>>
}
```

**Correct:**
```plantuml
@startuml
entity "User" as User {
    *ID: bigint <<PK>>
}
@enduml
```

### 3. Relationship Syntax

**Wrong:**
```plantuml
Entity1 --- Entity2 : relationship
```

**Correct:**
```plantuml
Entity1 -- Entity2 : relationship
```

### 4. CRUD Matrix Old Format

**Old Format (avoid):**
```plantuml
object "Entity1" as E1
actor "Admin"

Admin -up-> E1 : C,R,U,D
```

**New Format (use):**
```plantuml
note as CRUD_Matrix
| Entity / Actor | Admin | User |
| :------------- | :---: | :--: |
| Entity1        | C,R,U,D | R |
end note
```