import { expect,test } from '@playwright/test';

async function advanceUntilComplete(page:any){
 for(let step=0;step<70;step++){
  if(await page.getByRole('heading',{name:'Your draft, complete',exact:true}).count())return;
  const pick=page.getByRole('button',{name:'Select card',exact:true}).first();
  if(await pick.count()){
   await pick.click();
   await page.getByRole('button',{name:'Confirm pick'}).click();
   continue;
  }
  const place=page.getByRole('button',{name:/Place captain/}).first();
  if(await place.count()){
   await place.click();
   continue;
  }
  const slot=page.getByRole('button',{name:/Draft player/}).first();
  if(await slot.count()){
   await slot.click();
   continue;
  }
 }
 throw new Error('Draft did not complete within expected number of steps.');
}

test('XV Men: full real-content draft completes after coach selection',async({page})=>{
 const errors:string[]=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('/');
 await expect(page.getByRole('button',{name:/^XV Men/})).toBeVisible();
 await expect(page.getByRole('button',{name:/^XV Women/})).toBeVisible();
 await expect(page.getByRole('button',{name:/Sevens/i})).toHaveCount(0);
 await page.getByRole('button',{name:/^XV Men/}).click();
 await page.getByRole('button',{name:'Start XV Men draft'}).click();
 await expect(page.getByRole('heading',{name:'Choose your captain'})).toBeVisible();
 await page.getByRole('button',{name:'Full profile',exact:true}).first().click();
 await expect(page.getByRole('dialog')).toContainText('Acceleration');
 await page.getByRole('button',{name:'Close',exact:true}).click();
 await page.getByRole('button',{name:'Compare',exact:true}).nth(0).click();
 await page.getByRole('button',{name:'Compare',exact:true}).nth(0).click();
 await page.getByRole('button',{name:'Compare selected (2/2)',exact:true}).click();
 await expect(page.getByRole('dialog')).toContainText('Compare profiles');
 await page.getByRole('button',{name:'Close',exact:true}).click();
 await advanceUntilComplete(page);
 await expect(page.getByRole('heading',{name:'Your draft, complete'})).toBeVisible();
 await expect(page.getByText('REPLACEMENTS',{exact:false}).first()).toBeVisible();
 await expect(page.getByLabel('First player')).toHaveCount(0);
 await expect(page.getByLabel('Goal kicker')).toHaveCount(0);
 await expect(page.getByRole('button',{name:'Complete & freeze result'})).toHaveCount(0);
 await expect(page.getByRole('status')).toContainText('Saved on this device');
 const score=await page.locator('[class*=score] strong').textContent();
 await page.reload();
 await page.getByRole('button',{name:/Resume/}).first().click();
 await expect(page.getByRole('heading',{name:'Your draft, complete'})).toBeVisible();
 await expect(page.locator('[class*=score] strong')).toHaveText(score!);
 expect(errors).toEqual([]);
});

test('XV Women is a separate real-content draft mode',async({page})=>{
 await page.goto('/');
 await page.getByRole('button',{name:/^XV Women/}).click();
 await page.getByRole('button',{name:'Start XV Women draft'}).click();
 await expect(page.getByRole('heading',{name:'Choose your captain'})).toBeVisible();
 await expect(page.locator('article[aria-label]').first()).toBeVisible();
});

test('mobile keyboard start and card layout',async({page})=>{
 await page.setViewportSize({width:390,height:844});
 await page.goto('/');
 await expect(page.getByRole('heading',{name:'Choose your XV draft'})).toBeVisible();
 await page.getByRole('button',{name:'Start XV Men draft'}).focus();
 await page.keyboard.press('Enter');
 await expect(page.getByRole('heading',{name:'Choose your captain'})).toBeVisible();
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
 await page.getByRole('button',{name:'Select card',exact:true}).first().focus();
 await page.keyboard.press('Enter');await page.keyboard.press('Enter');
 await expect(page.getByRole('heading',{name:'Place your captain'})).toBeVisible();
});

test('export/import and concurrent tabs preserve recoverable drafts',async({page,context})=>{
 await page.goto('/');
 await page.getByRole('button',{name:'Start XV Men draft'}).click();
 await expect(page.getByRole('status')).toContainText('Saved on this device');
 const other=await context.newPage();await other.goto('/');await other.getByRole('button',{name:/Resume/}).click();
 await page.getByRole('button',{name:'Select card',exact:true}).first().click();await page.getByRole('button',{name:'Confirm pick'}).click();await expect(page.getByRole('status')).toContainText('Saved on this device');
 await other.getByRole('button',{name:'Select card',exact:true}).nth(1).click();await other.getByRole('button',{name:'Confirm pick'}).click();await expect(other.getByRole('status')).toContainText('Save conflict');
 const downloadPromise=other.waitForEvent('download');await other.getByRole('button',{name:'Export draft'}).click();const download=await downloadPromise;const path=await download.path();
 await other.getByRole('link',{name:/RUGBY DRAFT/}).click();await other.locator('input[type=file]').setInputFiles(path!);await expect(other.getByRole('heading',{name:'Place your captain'})).toBeVisible();await expect(other.getByRole('status')).toContainText('Saved on this device');
});
