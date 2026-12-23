# Provider algorithms and SMB authenticators are loaded dynamically.
-keep class org.bouncycastle.** { *; }
-keep class com.hierynomus.** { *; }
-keep class com.rapid7.** { *; }
# SMBJ uses MBassador's runtime annotations for event dispatch.
-keepattributes *Annotation*,Signature,InnerClasses,EnclosingMethod
-keep class net.engio.mbassy.** { *; }

# Desktop-only references absent from Android. MediaVault uses password/guest
# SMB, no GSS credentials, EL expressions or remote registry access. Rapid7
# also references RMI exceptions on malformed packet paths. Keep its bytecode
# intact above. Limit exceptions to the exact types in these libraries.
-dontwarn java.rmi.MarshalException
-dontwarn java.rmi.UnmarshalException
-dontwarn javax.activation.UnsupportedDataTypeException
-dontwarn javax.el.BeanELResolver
-dontwarn javax.el.ELContext
-dontwarn javax.el.ELResolver
-dontwarn javax.el.ExpressionFactory
-dontwarn javax.el.FunctionMapper
-dontwarn javax.el.ValueExpression
-dontwarn javax.el.VariableMapper
-dontwarn org.ietf.jgss.GSSContext
-dontwarn org.ietf.jgss.GSSCredential
-dontwarn org.ietf.jgss.GSSException
-dontwarn org.ietf.jgss.GSSManager
-dontwarn org.ietf.jgss.GSSName
-dontwarn org.ietf.jgss.Oid
