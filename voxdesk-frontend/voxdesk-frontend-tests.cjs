const { chromium } = require('playwright');
const fs = require('fs');

const email = process.env.VOXDESK_TEST_EMAIL;
const password = process.env.VOXDESK_TEST_PASSWORD;

const results = [];
let pageErrors = [];

function record(name, passed, details = '') {
    results.push({
        name,
        status: passed ? 'PASS' : 'FAIL',
        details
    });

    console.log(
        `${passed ? '[PASS]' : '[FAIL]'} ${name}` +
        (details ? ` | ${details}` : '')
    );
}

async function test(name, callback) {
    try {
        const outcome = await callback();
        if (outcome && typeof outcome === 'object' && 'passed' in outcome) {
            record(name, outcome.passed, outcome.details || '');
        } else {
            record(name, Boolean(outcome));
        }
    } catch (error) {
        record(name, false, error.message);
    }
}

(async () => {
    let browser;

    try {
        if (!email || !password) {
            throw new Error('Test credentials are missing.');
        }

        browser = await chromium.launch({ headless: true });

        const context = await browser.newContext({
            viewport: { width: 1366, height: 768 }
        });

        const page = await context.newPage();

        page.on('pageerror', error => {
            pageErrors.push(error.message);
        });

        console.log('\n========== 1. LOGIN PAGE TESTS ==========');

        await test('Login page loads', async () => {
            const response = await page.goto('http://localhost:4300');
            return response && response.status() === 200;
        });

        const emailInput = page.locator('#email');
        const passwordInput = page.locator('#password');
        const submitButton = page.locator('button.sign-in-button');

        await test('Email input visible', () => emailInput.isVisible());
        await test('Password input visible', () => passwordInput.isVisible());
        await test('Sign In button visible', () => submitButton.isVisible());

        console.log('\n========== 2. FORM VALIDATION ==========');

        await test('Empty email validation', async () => {
            await emailInput.fill('');
            await passwordInput.fill('');
            return !(await emailInput.evaluate(el => el.checkValidity()));
        });

        await test('Invalid email format validation', async () => {
            await emailInput.fill('invalid-email');
            return !(await emailInput.evaluate(el => el.checkValidity()));
        });

        console.log('\n========== 3. PASSWORD VISIBILITY ==========');

        await emailInput.fill(email);
        await passwordInput.fill(password);

        await test('Show password', async () => {
            await page.locator('.password-toggle').click();
            await page.waitForFunction(() =>
                document.querySelector('#password')?.type === 'text'
            );
            return await passwordInput.getAttribute('type') === 'text';
        });

        await test('Hide password', async () => {
            await page.locator('.password-toggle').click();
            await page.waitForFunction(() =>
                document.querySelector('#password')?.type === 'password'
            );
            return await passwordInput.getAttribute('type') === 'password';
        });

        console.log('\n========== 4. FORGOT PASSWORD ==========');

        await test('Forgot password information', async () => {
            await page.locator('.forgot-link').click();
            const message = page.locator('.login-message');
            await message.waitFor({ state: 'visible', timeout: 5000 });
            const text = (await message.textContent()) || '';
            return text.toLowerCase().includes('password recovery');
        });

        console.log('\n========== 5. WRONG PASSWORD TEST ==========');

        await test('Wrong password API rejection', async () => {
            await emailInput.fill(email);
            await passwordInput.fill(password + '_wrong');

            const responsePromise = page.waitForResponse(response =>
                response.url().includes('/api/auth/login') &&
                response.request().method() === 'POST',
                { timeout: 15000 }
            );

            await submitButton.click();

            const response = await responsePromise;
            return {
                passed: response.status() === 401 || response.status() === 403,
                details: `HTTP ${response.status()}`
            };
        });

        await test('Wrong password error message', async () => {
            const message = page.locator('.login-message');
            await message.waitFor({ state: 'visible', timeout: 10000 });
            const text = (await message.textContent()) || '';
            return text.toLowerCase().includes('invalid');
        });

        await test('Error message styling', async () => {
            return await page.locator('.login-message.error').count() > 0;
        });

        console.log('\n========== 6. LOADING STATE ==========');

        await page.unrouteAll();

        await page.route('**/api/auth/login', async route => {
            await new Promise(resolve => setTimeout(resolve, 1200));
            await route.continue();
        });

        await page.goto('http://localhost:4300');
        await emailInput.fill(email);
        await passwordInput.fill(password);

        const loadingResponse = page.waitForResponse(response =>
            response.url().includes('/api/auth/login') &&
            response.request().method() === 'POST',
            { timeout: 15000 }
        );

        await submitButton.click();

        await test('Submit button disabled while processing', async () => {
            return await submitButton.isDisabled();
        });

        await loadingResponse;
        await page.unrouteAll();

        await test('Submit button enabled after response', async () => {
            await page.waitForFunction(() =>
                !document.querySelector('button.sign-in-button')?.disabled
            );
            return !(await submitButton.isDisabled());
        });

        console.log('\n========== 7. REMEMBER ME - LOCAL STORAGE ==========');

        await page.goto('http://localhost:4300');
        await emailInput.fill(email);
        await passwordInput.fill(password);

        const remember = page.locator('input[name="rememberMe"]');
        await page.locator('label.remember-option').click();

        const localResponsePromise = page.waitForResponse(response =>
            response.url().includes('/api/auth/login') &&
            response.request().method() === 'POST',
            { timeout: 15000 }
        );

        await submitButton.click();
        const localResponse = await localResponsePromise;

        await test('Remember Me login successful', () =>
            localResponse.status() === 200
        );

        await test('Token saved in localStorage', async () => {
            return await page.evaluate(() =>
                !!localStorage.getItem('voxdesk_token')
            );
        });

        await test('User data saved in localStorage', async () => {
            return await page.evaluate(() =>
                !!localStorage.getItem('voxdesk_user')
            );
        });

        await test('No duplicate session token', async () => {
            return await page.evaluate(() =>
                !sessionStorage.getItem('voxdesk_token')
            );
        });

        console.log('\n========== 8. REMEMBER ME - SESSION STORAGE ==========');

        await page.goto('http://localhost:4300');

        // Start with clean browser storage
        await page.evaluate(() => {
            localStorage.clear();
            sessionStorage.clear();
        });

        await emailInput.fill(email);
        await passwordInput.fill(password);

        // Remember Me must remain unchecked (default false)
        const rememberCheckbox = page.locator('input[name="rememberMe"]');
        const rememberIsUnchecked = !(await rememberCheckbox.isChecked());

        console.log(
            rememberIsUnchecked
                ? '[PASS] Remember Me is unchecked by default'
                : '[FAIL] Remember Me is unexpectedly checked'
        );

        const sessionResponsePromise = page.waitForResponse(response =>
            response.url().includes('/api/auth/login') &&
            response.request().method() === 'POST',
            { timeout: 15000 }
        );

        await submitButton.click();
        const sessionResponse = await sessionResponsePromise;

        await test('Session login successful', () =>
            sessionResponse.status() === 200
        );

        await test('Token saved in sessionStorage', async () => {
            return await page.evaluate(() =>
                !!sessionStorage.getItem('voxdesk_token')
            );
        });

        await test('No localStorage token when Remember Me is off', async () => {
            return await page.evaluate(() =>
                !localStorage.getItem('voxdesk_token')
            );
        });

        console.log('\n========== 9. RESPONSIVE TESTS ==========');

        const viewports = [
            { name: 'Desktop 1920x1080', width: 1920, height: 1080 },
            { name: 'Laptop 1366x768', width: 1366, height: 768 },
            { name: 'Tablet 768x1024', width: 768, height: 1024 },
            { name: 'Mobile 390x844', width: 390, height: 844 },
            { name: 'Small Mobile 320x720', width: 320, height: 720 }
        ];

        for (const size of viewports) {
            await test(size.name, async () => {
                await page.setViewportSize({
                    width: size.width,
                    height: size.height
                });

                await page.waitForTimeout(300);

                const dimensions = await page.evaluate(() => ({
                    viewport: window.innerWidth,
                    document: document.documentElement.scrollWidth,
                    loginVisible: !!document.querySelector('.login-section')
                }));

                await page.screenshot({
                    path: `voxdesk-${size.width}x${size.height}.png`,
                    fullPage: true
                });

                return dimensions.loginVisible &&
                    dimensions.document <= dimensions.viewport;
            });
        }

        console.log('\n========== 10. JAVASCRIPT ERROR TEST ==========');

        record(
            'No uncaught JavaScript errors',
            pageErrors.length === 0,
            pageErrors.join(' | ')
        );

        await browser.close();
        browser = null;

    } catch (error) {
        record('Test execution completed', false, error.message);
    } finally {
        if (browser) await browser.close().catch(() => {});
    }

    const passed = results.filter(item => item.status === 'PASS').length;
    const failed = results.filter(item => item.status === 'FAIL').length;

    fs.writeFileSync(
        'voxdesk-frontend-test-report.json',
        JSON.stringify(results, null, 2)
    );

    console.log('\n========== VOXDESK FINAL UI REPORT ==========');
    console.log(`PASSED: ${passed}`);
    console.log(`FAILED: ${failed}`);
    console.log(`TOTAL: ${results.length}`);
    console.log('Report saved: voxdesk-frontend-test-report.json');

    if (failed > 0) process.exitCode = 1;
})();
