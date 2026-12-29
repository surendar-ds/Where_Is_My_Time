import {PGlite} from '@electric-sql/pglite'
import {postgis} from '@electric-sql/pglite-postgis'
import fs from 'node:fs'
import assert from 'node:assert/strict'
const pg=new PGlite({extensions:{postgis}})
try{
 for(const file of ['db/schema.sql','db/seed.sql'])await pg.exec(fs.readFileSync(file,'utf8'))
 await pg.exec('SET search_path=wimt,public')
 const scalar=async sql=>(await pg.query(sql)).rows[0].n
 for(const t of ['users','road_segments','trips','segment_loads'])console.log(t,await scalar('select count(*) n from '+t))
 assert.equal(await scalar('select count(*) n from users where synthetic'),2075)
 assert.equal(await scalar('select count(*) n from road_segments where not ST_IsValid(geom)'),0)
 assert((await scalar("select count(*) n from trips where mode='bus'"))>0)
 await assert.rejects(pg.exec("UPDATE trips SET fixed_route=ARRAY[1] WHERE mode='bus'"),/fixed service/)
 await assert.rejects(pg.exec('UPDATE trips SET probability=2'),/check constraint/)
 await pg.exec("insert into reservations select t.id,l.segment,l.bucket,0.9 from trips t cross join segment_loads l where mode='car' limit 1")
 assert.equal(Number(await scalar('select max(load_pcu) n from forecast')),0.9)
 console.log('PASS PostGIS, constraints, bus immutability and forecast')
}finally{await pg.close()}
