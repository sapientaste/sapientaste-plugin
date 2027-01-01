// press_check.m — built and loaded by press_check.py into an app that runs in the iOS Simulator. Never part of the app.
// It holds every button on the screen with a real finger, writes down where every small layer stands in each frame,
// then cancels the touch: the button looks pressed, its action never runs, nothing is sent, bought or deleted.
#import <UIKit/UIKit.h>
#import <dlfcn.h>
#import <mach/mach_time.h>

@interface UITouch (Finger)
- (void)setWindow:(UIWindow *)w; - (void)setView:(UIView *)v; - (void)setGestureView:(UIView *)v; - (void)setTapCount:(NSUInteger)n;
- (void)setPhase:(UITouchPhase)p; - (void)setTimestamp:(NSTimeInterval)t; - (void)_setLocationInWindow:(CGPoint)p resetPrevious:(BOOL)r;
- (void)_setIsFirstTouchForView:(BOOL)f; - (void)_setHidEvent:(void *)e; - (void)_setResponder:(id)r;
@end
@interface NSObject (Finger)
+ (id)contextWithPoint:(CGPoint)p radius:(double)r; - (id)_hitTestWithContext:(id)c;
@end
@interface UIEvent (Finger)
- (void)_clearTouches; - (void)_addTouch:(UITouch *)t forDelayedDelivery:(BOOL)d; - (void)_setHIDEvent:(void *)e;
@end
@interface UIApplication (Finger)
- (UIEvent *)_touchesEvent;
@end
typedef void *(*Hand)(CFAllocatorRef, uint64_t, uint32_t, uint32_t, uint32_t, uint32_t, uint32_t, double, double, double, double, double, Boolean, Boolean, uint32_t);
typedef void *(*Tip)(CFAllocatorRef, uint64_t, uint32_t, uint32_t, uint32_t, double, double, double, double, double, Boolean, Boolean, uint32_t);

static NSString *Setting(NSString *name) { return NSProcessInfo.processInfo.environment[name]; }

static void *Library(NSString *path) {
  return dlopen(path.UTF8String, RTLD_NOW) ?: dlopen([(Setting(@"SIMULATOR_ROOT") ?: @"") stringByAppendingString:path].UTF8String, RTLD_NOW);
}

static UIWindow *Window(void) {
  for (UIScene *s in UIApplication.sharedApplication.connectedScenes)
    if ([s isKindOfClass:UIWindowScene.class]) for (UIWindow *w in ((UIWindowScene *)s).windows) if (w.isKeyWindow) return w;
  return nil;
}

/// One finger, sent the way the glass sends it.
static void Send(UITouch *touch, UITouchPhase phase, CGPoint p) {
  static Hand hand; static Tip tip; static void (*append)(void *, void *, uint32_t); static void (*set)(void *, uint32_t, long);
  if (!hand) {
    void *kit = Library(@"/System/Library/Frameworks/IOKit.framework/IOKit");
    hand = dlsym(kit, "IOHIDEventCreateDigitizerEvent"); tip = dlsym(kit, "IOHIDEventCreateDigitizerFingerEvent");
    append = dlsym(kit, "IOHIDEventAppendEvent"); set = dlsym(kit, "IOHIDEventSetIntegerValue");
  }
  BOOL down = phase == UITouchPhaseBegan; uint64_t now = mach_absolute_time(); uint32_t display = (11 << 16) | 25;
  void *event = hand(kCFAllocatorDefault, now, 3, 0, 0, 2, 0, 0, 0, 0, 0, 0, false, true, 0), *finger = tip(kCFAllocatorDefault, now, 1, 2, 3, p.x, p.y, 0, 0, 0, down, down, 0);
  set(event, display, 1); set(finger, display, 1); append(event, finger, 0);
  [touch setPhase:phase]; [touch setTimestamp:NSProcessInfo.processInfo.systemUptime]; [touch _setLocationInWindow:p resetPrevious:down]; [touch _setHidEvent:event];
  UIEvent *all = UIApplication.sharedApplication._touchesEvent;
  [all _clearTouches]; [all _setHIDEvent:event]; [all _addTouch:touch forDelayedDelivery:NO]; [UIApplication.sharedApplication sendEvent:all];
}

/// A touch that is aimed at what stands under the point, in UIKit, SwiftUI and React Native.
static UITouch *Aim(CGPoint p) {
  UIWindow *w = Window(); UIView *view = [w hitTest:p withEvent:nil]; UITouch *t = [UITouch new];
  [t setWindow:w]; [t setTapCount:1]; [t _setLocationInWindow:p resetPrevious:YES]; [t setView:view];
  if ([t respondsToSelector:@selector(setGestureView:)]) [t setGestureView:view];
  if ([t respondsToSelector:@selector(_setIsFirstTouchForView:)]) [t _setIsFirstTouchForView:YES];
  Class Context = NSClassFromString(@"_UIHitTestContext");
  if ([Context respondsToSelector:@selector(contextWithPoint:radius:)]) for (UIView *v = view; v; v = v.superview) {
    if (![v respondsToSelector:@selector(_hitTestWithContext:)]) continue;
    id responder = [v _hitTestWithContext:[Context contextWithPoint:[v convertPoint:p fromView:nil] radius:0]];
    if (responder) { if ([t respondsToSelector:@selector(_setResponder:)]) [t _setResponder:responder]; break; }
  }
  return t;
}

@interface PressCheck : NSObject
@property CADisplayLink *link; @property NSMutableArray *frames, *presses; @property NSArray *buttons;
@property UITouch *touch; @property CGPoint point; @property NSUInteger next, down, up; @property double since;
@end

@implementation PressCheck
- (void)layers:(CALayer *)l of:(CALayer *)root seen:(float)seen into:(NSMutableArray *)a {
  CALayer *p = l.presentationLayer ?: l; seen *= p.opacity;
  if (p.hidden || seen < .05) return;
  CGSize z = p.bounds.size; NSString *kind = NSStringFromClass(l.class);
  BOOL drawn = l.contents || [l isKindOfClass:CAShapeLayer.class] || [kind containsString:@"Drawing"] || [kind containsString:@"Image"] || (p.backgroundColor && CGColorGetAlpha(p.backgroundColor) > 0);
  if (drawn && z.width > 4 && z.height > 4 && z.width < 60 && z.height < 60) {
    CGRect r = [p convertRect:p.bounds toLayer:root];
    [a addObject:@[@((uintptr_t)l), @(CGRectGetMidX(r)), @(CGRectGetMidY(r)), @(r.size.width), @(r.size.height)]];
  }
  for (CALayer *s in l.sublayers) [self layers:s of:root seen:seen into:a];
}

- (void)find:(id)e into:(NSMutableArray *)a depth:(int)d {
  if (!e || d > 60) return;
  UIAccessibilityTraits traits = [e respondsToSelector:@selector(accessibilityTraits)] ? [e accessibilityTraits] : 0;
  if ([e isAccessibilityElement] && (traits & UIAccessibilityTraitButton) && !(traits & UIAccessibilityTraitNotEnabled)) {
    CGRect f = [e accessibilityFrame]; CGPoint mid = CGPointMake(CGRectGetMidX(f), CGRectGetMidY(f));
    if (CGRectContainsPoint(CGRectInset(Window().bounds, 2, 20), mid)) [a addObject:@{@"name": [e accessibilityLabel] ?: @"?", @"box": @[@(f.origin.x), @(f.origin.y), @(f.size.width), @(f.size.height)]}];
    return;
  }
  NSArray *kids = [e accessibilityElements]; NSInteger n = kids ? 0 : [e accessibilityElementCount];
  for (id k in kids) [self find:k into:a depth:d + 1];
  if (n != NSNotFound && n < 400) for (NSInteger i = 0; i < n; i++) [self find:[e accessibilityElementAtIndex:i] into:a depth:d + 1];
  if ([e isKindOfClass:UIView.class]) for (UIView *v in [e subviews]) [self find:v into:a depth:d + 1];
}

- (void)start {
  NSMutableArray *a = [NSMutableArray array]; [self find:Window() into:a depth:0];
  NSMutableArray *once = [NSMutableArray array]; for (id b in a) if (![once containsObject:b]) [once addObject:b];
  NSInteger most = Setting(@"PRESS_MOST").integerValue ?: 40;
  self.buttons = once.count > most ? [once subarrayWithRange:NSMakeRange(0, most)] : once; self.presses = [NSMutableArray array]; [self turn];
}

- (void)turn {
  if (self.next == self.buttons.count) { [self save]; return; }
  NSArray *b = self.buttons[self.next][@"box"]; self.point = CGPointMake([b[0] doubleValue] + [b[2] doubleValue] / 2, [b[1] doubleValue] + [b[3] doubleValue] / 2);
  self.frames = [NSMutableArray array]; self.touch = nil; self.up = 0; self.since = CACurrentMediaTime();
  self.link = [CADisplayLink displayLinkWithTarget:self selector:@selector(frame)]; [self.link addToRunLoop:NSRunLoop.mainRunLoop forMode:NSRunLoopCommonModes];
}

/// 12 frames untouched (what moves by itself?), 14 frames held, then the touch is taken back.
- (void)frame {
  CALayer *root = Window().layer; NSMutableArray *a = [NSMutableArray array];
  [self layers:root of:root.presentationLayer ?: root seen:1 into:a]; [self.frames addObject:a];
  double now = CACurrentMediaTime(); NSUInteger n = self.frames.count;
  if (!self.touch) {
    if (n < 12 || now < self.since + .2) return;
    self.touch = Aim(self.point); self.down = n; self.since = now; Send(self.touch, UITouchPhaseBegan, self.point);
  } else if (!self.up) {
    if (n < self.down + 14 || now < self.since + .3) return;
    self.up = n; self.since = now; Send(self.touch, UITouchPhaseCancelled, self.point);
  } else if (now > self.since + .5) {
    [self.link invalidate]; NSMutableDictionary *o = [self.buttons[self.next] mutableCopy]; o[@"down"] = @(self.down); o[@"up"] = @(self.up); o[@"frames"] = self.frames;
    [self.presses addObject:o]; self.next++; dispatch_async(dispatch_get_main_queue(), ^{ [self turn]; });
  }
}

- (void)save {
  NSString *f = [NSSearchPathForDirectoriesInDomains(NSCachesDirectory, NSUserDomainMask, YES)[0] stringByAppendingPathComponent:@"press_check.json"];
  [[NSJSONSerialization dataWithJSONObject:self.presses options:0 error:nil] writeToFile:f atomically:YES];
}
@end

__attribute__((constructor)) static void Begin(void) {
  void (*reading)(int) = dlsym(Library(@"/usr/lib/libAccessibility.dylib"), "_AXSSetAutomationEnabled"); if (reading) reading(1);   // SwiftUI lists its buttons
  [NSNotificationCenter.defaultCenter addObserverForName:UIApplicationDidFinishLaunchingNotification object:nil queue:nil usingBlock:^(NSNotification *n) {
    static PressCheck *check; check = [PressCheck new]; double wait = Setting(@"PRESS_WAIT").doubleValue ?: 3;
    dispatch_after(dispatch_time(0, wait * NSEC_PER_SEC), dispatch_get_main_queue(), ^{ [check start]; });
  }];
}
