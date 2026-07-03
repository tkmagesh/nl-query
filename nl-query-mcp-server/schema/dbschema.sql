
/* Create the tables */
CREATE TABLE productlines (
  -- Product line name used to group related products in the catalog.
  productLine varchar(50),
  -- Plain-text description of the product line for display or reporting.
  textDescription varchar(4000) DEFAULT NULL,
  -- HTML-formatted description of the product line for rich content views.
  htmlDescription mediumtext,
  -- Binary image data representing the product line.
  image mediumblob,
  PRIMARY KEY (productLine)
);

CREATE TABLE products (
  -- Unique product identifier used throughout orders and inventory records.
  productCode varchar(15),
  -- Customer-facing name of the product.
  productName varchar(70) NOT NULL,
  -- Product line category that classifies the product.
  productLine varchar(50) NOT NULL,
  -- Scale or size ratio that describes the product model.
  productScale varchar(10) NOT NULL,
  -- Vendor or manufacturer that supplies the product.
  productVendor varchar(50) NOT NULL,
  -- Detailed narrative description of the product.
  productDescription text NOT NULL,
  -- Current inventory quantity available in stock.
  quantityInStock smallint(6) NOT NULL,
  -- Purchase cost paid by the business for the product.
  buyPrice decimal(10,2) NOT NULL,
  -- Manufacturer's suggested retail price for the product.
  MSRP decimal(10,2) NOT NULL,
  PRIMARY KEY (productCode),
  -- Ensures each product belongs to an existing product line.
  FOREIGN KEY (productLine) REFERENCES productlines (productLine)
);

CREATE TABLE offices (
  -- Unique office identifier used by employee records.
  officeCode varchar(10),
  -- City where the office is located.
  city varchar(50) NOT NULL,
  -- Main phone number for the office.
  phone varchar(50) NOT NULL,
  -- Primary street address for the office.
  addressLine1 varchar(50) NOT NULL,
  -- Optional additional address information for the office.
  addressLine2 varchar(50) DEFAULT NULL,
  -- State or province where the office is located, when applicable.
  state varchar(50) DEFAULT NULL,
  -- Country where the office is located.
  country varchar(50) NOT NULL,
  -- Postal or ZIP code for the office address.
  postalCode varchar(15) NOT NULL,
  -- Sales territory assigned to the office.
  territory varchar(10) NOT NULL,
  PRIMARY KEY (officeCode)
);

CREATE TABLE employees (
  -- Unique employee identifier used for assignments and reporting hierarchy.
  employeeNumber int,
  -- Employee's family or last name.
  lastName varchar(50) NOT NULL,
  -- Employee's given or first name.
  firstName varchar(50) NOT NULL,
  -- Internal phone extension for reaching the employee.
  extension varchar(10) NOT NULL,
  -- Business email address for the employee.
  email varchar(100) NOT NULL,
  -- Office location where the employee is assigned.
  officeCode varchar(10) NOT NULL,
  -- Manager employee number that this employee reports to, when applicable.
  reportsTo int DEFAULT NULL,
  -- Employee's role or job title in the organization.
  jobTitle varchar(50) NOT NULL,
  PRIMARY KEY (employeeNumber),
  -- Links an employee to their manager in the employee hierarchy.
  FOREIGN KEY (reportsTo) REFERENCES employees (employeeNumber),
  -- Ensures each employee is assigned to an existing office.
  FOREIGN KEY (officeCode) REFERENCES offices (officeCode)
);

CREATE TABLE customers (
  -- Unique customer identifier used across orders and payments.
  customerNumber int,
  -- Registered business or customer account name.
  customerName varchar(50) NOT NULL,
  -- Last name of the primary customer contact.
  contactLastName varchar(50) NOT NULL,
  -- First name of the primary customer contact.
  contactFirstName varchar(50) NOT NULL,
  -- Main phone number for the customer account.
  phone varchar(50) NOT NULL,
  -- Primary street address for the customer.
  addressLine1 varchar(50) NOT NULL,
  -- Optional additional address information for the customer.
  addressLine2 varchar(50) DEFAULT NULL,
  -- City where the customer is located.
  city varchar(50) NOT NULL,
  -- State or province where the customer is located, when applicable.
  state varchar(50) DEFAULT NULL,
  -- Postal or ZIP code for the customer address, when available.
  postalCode varchar(15) DEFAULT NULL,
  -- Country where the customer is located.
  country varchar(50) NOT NULL,
  -- Employee assigned as the customer's sales representative.
  salesRepEmployeeNumber int DEFAULT NULL,
  -- Maximum credit amount approved for the customer account.
  creditLimit decimal(10,2) DEFAULT NULL,
  PRIMARY KEY (customerNumber),
  -- Links the customer account to its assigned sales representative.
  FOREIGN KEY (salesRepEmployeeNumber) REFERENCES employees (employeeNumber)
);

CREATE TABLE payments (
  -- Customer account that made the payment.
  customerNumber int,
  -- Check or payment reference number provided for the transaction.
  checkNumber varchar(50) NOT NULL,
  -- Date when the payment was received or recorded.
  paymentDate date NOT NULL,
  -- Monetary amount paid by the customer.
  amount decimal(10,2) NOT NULL,
  PRIMARY KEY (customerNumber,checkNumber),
  -- Ensures each payment is associated with an existing customer account.
  FOREIGN KEY (customerNumber) REFERENCES customers (customerNumber)
);

CREATE TABLE orders (
  -- Unique order identifier used to track the sale.
  orderNumber int,
  -- Date when the order was placed.
  orderDate date NOT NULL,
  -- Date by which the customer requires the order.
  requiredDate date NOT NULL,
  -- Date when the order was shipped, when available.
  shippedDate date DEFAULT NULL,
  -- Current fulfillment status of the order.
  status varchar(15) NOT NULL,
  -- Optional notes or special handling details for the order.
  comments text,
  -- Customer account that placed the order.
  customerNumber int NOT NULL,
  PRIMARY KEY (orderNumber),
  -- Ensures each order is associated with an existing customer account.
  FOREIGN KEY (customerNumber) REFERENCES customers (customerNumber)
);

CREATE TABLE orderdetails (
  -- Order that contains this line item.
  orderNumber int,
  -- Product purchased on this order line.
  productCode varchar(15) NOT NULL,
  -- Number of units ordered for the product.
  quantityOrdered int NOT NULL,
  -- Unit price charged for the product on this order.
  priceEach decimal(10,2) NOT NULL,
  -- Sequence number of the line item within the order.
  orderLineNumber smallint(6) NOT NULL,
  PRIMARY KEY (orderNumber,productCode),
  -- Ensures each order detail line belongs to an existing order.
  FOREIGN KEY (orderNumber) REFERENCES orders (orderNumber),
  -- Ensures each order detail line references an existing product.
  FOREIGN KEY (productCode) REFERENCES products (productCode)
);

