// Creates and fills the database from app/lib/placeholder-data.ts. Safe to run again.
import bcrypt from 'bcrypt';
import postgres from 'postgres';
import { users, customers, invoices, revenue } from '../app/lib/placeholder-data.ts';

const sql = postgres(process.env.POSTGRES_URL, { onnotice: () => {} });
await sql`DROP TABLE IF EXISTS users, customers, invoices, revenue`;
await sql`CREATE TABLE users (id UUID PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, password TEXT NOT NULL)`;
await sql`CREATE TABLE customers (id UUID DEFAULT gen_random_uuid() PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL, image_url TEXT NOT NULL)`;
await sql`CREATE TABLE invoices (id UUID DEFAULT gen_random_uuid() PRIMARY KEY, customer_id UUID NOT NULL, amount INT NOT NULL, status TEXT NOT NULL, date DATE NOT NULL)`;
await sql`CREATE TABLE revenue (month VARCHAR(4) NOT NULL UNIQUE, revenue INT NOT NULL)`;
for (const u of users) await sql`INSERT INTO users ${sql({ ...u, password: await bcrypt.hash(u.password, 10) })}`;
for (const c of customers) await sql`INSERT INTO customers ${sql(c)}`;
for (const i of invoices) await sql`INSERT INTO invoices ${sql(i)}`;
for (const r of revenue) await sql`INSERT INTO revenue ${sql(r)}`;
await sql.end();
